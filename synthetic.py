"""Generate designed cases for the fictional briefing workflow."""
import csv
from datetime import date, timedelta
from pathlib import Path

FIELDS = ("id", "published", "headline", "review_needed")
# Expected decisions are scenario assumptions, including deliberately ambiguous cases.
DEVELOPMENT = (
    ("Gold Coast beach closed after overnight swell", 1),
    ("Brisbane museum opens new exhibition", 0),
    ("Sunshine Coast track closure affects beach access", 1),
    ("Gold Coast café introduces lunch menu", 0),
)
EVALUATION = (
    ("Gold Coast beach closed after storm", 1),
    ("Sunshine Coast erosion restricts beach access", 1),
    ("Brisbane ferry disruption affects tour meeting point", 1),
    ("Noosa shark sighting prompts patrol", 1),
    ("Gold Coast festival celebrates surf history", 0),
    ("Sunshine Coast beach closure lifted", 0),
    ("Brisbane ferry disruption exercise for staff", 0),
    ("Noosa café gains waterfront seating", 0),
    ("Sydney beach closed after high surf", 0),
    ("Gold Coast heat warning for coastal walkers", 1),
    ("Water quality advisory issued at Burleigh Heads", 1),
    ("Gold Coast evacuation exhibit opens on Friday", 0),
    ("Sunshine Coast patrol changes may affect swimmers", 1),
    ("Brisbane public holiday guide released", 0),
    ("Gold Coast storm season photo competition opens", 0),
    ("Noosa access road blocked ahead of weekend", 1),
)
CUTOFF = date(2025, 2, 3)


def generate(path: Path) -> None:
    rows = []
    for start, prefix, cases in (
        (date(2025, 1, 20), "dev", DEVELOPMENT),
        (CUTOFF, "eval", EVALUATION),
    ):
        for i, (headline, label) in enumerate(cases):
            rows.append({
                "id": f"{prefix}-{i:02d}",
                "published": str(start + timedelta(days=i // 2)),
                "headline": headline,
                "review_needed": label,
            })
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
