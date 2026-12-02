"""Generate the interactive offline review desk from the Python screening rules."""
import json
from pathlib import Path

from briefing import flags, LOCATION, EXTENDED, EXCLUSION
from synthetic import EVALUATION

ROOT = Path(__file__).resolve().parent


def build():
    rows = []
    for title, expected in EVALUATION:
        text = title.casefold()
        place, issue, exclusion = (rule.search(text) for rule in (LOCATION, EXTENDED, EXCLUSION))
        reason = ('Place outside vocabulary' if not place else 'No matching issue phrase' if not issue
                  else 'Context exclusion: ' + exclusion.group() if exclusion
                  else place.group().title() + ' · ' + issue.group())
        rows.append(dict(title=title, expected=expected, decisions=flags(text), reason=reason))
    metrics = ROOT / 'review-desk.template.html'
    (ROOT / 'review-desk.html').write_text(metrics.read_text().replace('/*DATA*/[]', json.dumps(rows)))


if __name__ == '__main__':
    build()
