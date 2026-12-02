"""Prepare a blind review sheet or score a completed sheet."""
import argparse
import csv
from pathlib import Path

from briefing import flags, load
from edition import analyse
from synthetic import FIELDS


def prepare(exports, sheet):
    details = analyse(exports)[3]
    with sheet.open('x', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(FIELDS)
        for index, (day, title, _) in enumerate(details, 1):
            writer.writerow([index, day, title, ''])


def score(sheet):
    articles = load(sheet)
    for index, name in enumerate(('Generic keywords', 'Regional context')):
        decisions = [(flags(a.headline)[index], a.review_needed) for a in articles]
        caught = decisions.count((1, 1))
        missed = decisions.count((0, 1))
        extra = decisions.count((1, 0))
        print(f'{name}: {caught} relevant caught, {missed} relevant missed, '
              f'{extra} unnecessary flags, {caught + extra}/{len(articles)} sent for reading.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    new = commands.add_parser('prepare')
    new.add_argument('sheet', type=Path)
    new.add_argument('exports', nargs='+', type=Path)
    commands.add_parser('score').add_argument('sheet', type=Path)
    args = parser.parse_args()
    if args.action == 'prepare':
        prepare(args.exports, args.sheet)
    else:
        score(args.sheet)
