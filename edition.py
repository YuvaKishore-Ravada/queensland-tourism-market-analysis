"""Build an offline editorial briefing from authorised Guardian search exports."""
import argparse
from collections import Counter
from datetime import datetime, timedelta, timezone
from html import escape
import json
from pathlib import Path

from briefing import LOCATION, EXTENDED, EXCLUSION, flags


def analyse(paths):
    articles = {}
    received = 0
    for path in paths:
        response = json.loads(path.read_text(encoding='utf-8'))['response']
        if response['status'] != 'ok' or not isinstance(response['results'], list):
            raise ValueError(f'Invalid search response in {path.name}')
        for row in response['results']:
            received += 1
            title = row['webTitle'].strip()
            key = row['id']
            if not key or not title:
                raise ValueError('An article has an empty ID or headline')
            timestamp = datetime.fromisoformat(row['webPublicationDate'].replace('Z', '+00:00'))
            if timestamp.tzinfo is None:
                raise ValueError('Publication dates must include a timezone')
            record = (timestamp.astimezone(timezone.utc).date(), title)
            if key in articles and articles[key] != record:
                raise ValueError('Conflicting versions of an article ID')
            articles[key] = record

    weeks = Counter()
    outcomes = Counter()
    details = []
    for day, title in sorted(articles.values(), reverse=True):
        text = ' '.join(title.casefold().split())
        place, issue = LOCATION.search(text), EXTENDED.search(text)
        flagged = flags(text)[1]
        if flagged:
            reason = f'Review · {place.group()} / {issue.group()}'
        elif not place:
            reason = 'No recognised regional place'
        elif not issue:
            reason = 'Regional place without a recognised issue'
        else:
            reason = 'Suppressed by context · ' + EXCLUSION.search(text).group()
        weeks[str(day - timedelta(days=day.weekday()))] += 1
        outcomes[reason] += 1
        details.append((str(day), title, reason))
    return received, weeks, outcomes, details


def render(result, private=False):
    received, weeks, outcomes, details = result
    def table(headers, rows):
        return ('<table><thead><tr>' + ''.join(f'<th>{escape(h)}</th>' for h in headers)
                + '</tr></thead><tbody>' + ''.join('<tr>' + ''.join(
                    f'<td>{escape(str(cell))}</td>' for cell in row) + '</tr>' for row in rows)
                + '</tbody></table>')
    flagged = sum(count for reason, count in outcomes.items() if reason.startswith('Review ·'))
    return ('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
            '<title>South East Queensland tourism briefing</title><style>body{font:17px/1.6 system-ui;'
            'max-width:52rem;margin:3rem auto;padding:0 1rem;color:#183533}h1{line-height:1.15}'
            'table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:.5rem;border-bottom:1px solid #cad9d6}'
            '</style><main><h1>South East Queensland tourism briefing</h1>'
            f'<p><strong>{flagged} of {len(details)} unique headlines flagged for editorial review.</strong> '
            f'{received - len(details)} repeat records removed.</p>'
            '<p>A flag requires a recognised regional place and issue in the headline. A guide should verify each flag '
            'before using it in a visitor briefing. An unflagged story can still be relevant.</p>'
            '<h2>Screening decisions</h2>' + table(['Reason', 'Articles'], sorted(outcomes.items()))
            + '<h2>Coverage in the supplied sample</h2>' + table(['Week starting Monday (UTC)', 'Articles'], sorted(weeks.items()))
            + '<p>Counts describe the supplied search pages. Coverage of regional news and accuracy on real stories '
            'are unknown. Article bodies and independent review labels were unavailable.</p>'
            + ('<h2>Private editorial worksheet</h2>' + table(['Date', 'Headline', 'Decision'], details) if private else '')
            + '</main></html>')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exports', nargs='+', type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--private', action='store_true', help='Include source headlines for local editorial review')
    args = parser.parse_args()
    args.output.write_text(render(analyse(args.exports), args.private), encoding='utf-8')
