"""Build the synthetic tourism briefing and compare rule decisions."""
import argparse
import csv
import json
import re
import sqlite3
import tempfile
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Iterable

from synthetic import CUTOFF, FIELDS, generate


@dataclass(frozen=True)
class Article:
    published: date
    headline: str
    review_needed: int


LOCATION = re.compile(r"\b(gold coast|sunshine coast|brisbane|noosa|burleigh heads)\b")
BASELINE = re.compile(r"\b(closed|closure|warning|storm)\b")
EXTENDED = re.compile(
    r"\b(closed|closure|warning|erosion|disruption|shark sighting|"
    r"water quality advisory|blocked)\b"
)
EXCLUSION = re.compile(r"\b(lifted|exercise|exhibit|photo competition)\b")


def load(path: Path) -> list[Article]:
    articles = {}
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("Unexpected CSV columns")
        for row in reader:
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"Invalid columns at line {reader.line_num}")
            identifier = row["id"].strip()
            headline = " ".join(row["headline"].casefold().split())
            if not identifier or not headline or row["review_needed"] not in {"0", "1"}:
                raise ValueError(f"Invalid record at line {reader.line_num}")
            published = date.fromisoformat(row["published"])
            article = Article(published, headline, int(row["review_needed"]))
            if identifier in articles and articles[identifier] != article:
                raise ValueError(f"Conflicting ID at line {reader.line_num}")
            articles[identifier] = article
    if not articles:
        raise ValueError("Expected at least one record")
    return list(articles.values())


def flags(headline: str) -> tuple[int, int]:
    """Flag on text alone, without access to the reference decision."""
    baseline = bool(BASELINE.search(headline))
    regional = LOCATION.search(headline) and EXTENDED.search(headline)
    return int(baseline), int(bool(regional and not EXCLUSION.search(headline)))


def evaluate(articles: Iterable[Article]) -> tuple[dict, list]:
    articles = list(articles)
    development = {a.headline for a in articles if a.published < CUTOFF}
    evaluation = [a for a in articles if a.published >= CUTOFF]
    if not evaluation or development.intersection(a.headline for a in evaluation):
        raise ValueError("Expected a non-empty evaluation set with no development headline overlap")

    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE decisions (week TEXT, expected INT, baseline INT, regional INT)")
        db.executemany(
            "INSERT INTO decisions VALUES (?, ?, ?, ?)",
            ((str(a.published - timedelta(days=a.published.weekday())),
              a.review_needed, *flags(a.headline)) for a in evaluation),
        )
        weekly = db.execute(
            """SELECT week, COUNT(*), SUM(expected), SUM(baseline), SUM(regional)
               FROM decisions GROUP BY week ORDER BY week"""
        ).fetchall()
        metrics = {}
        for rule in ("baseline", "regional"):
            tp, fp, fn, tn = db.execute(f"""
                SELECT SUM({rule} = 1 AND expected = 1),
                       SUM({rule} = 1 AND expected = 0),
                       SUM({rule} = 0 AND expected = 1),
                       SUM({rule} = 0 AND expected = 0)
                FROM decisions
            """).fetchone()
            metrics[rule] = {
                "tp": tp, "fp": fp, "fn": fn, "tn": tn,
                "precision": tp / (tp + fp) if tp + fp else None,
                "recall": tp / (tp + fn) if tp + fn else None,
            }
    return {"evaluation_from": str(CUTOFF), "evaluation_rows": len(evaluation),
            "data": "synthetic", "rules": metrics}, weekly


def chart(metrics: dict) -> str:
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 620 260" role="img" aria-labelledby="title">',
        '<title id="title">Synthetic headline triage errors by rule</title>',
        '<rect width="620" height="260" fill="#f4f8fa"/>',
        '<g font-family="sans-serif" fill="#142b3d">',
        '<text x="24" y="36" font-size="22">Synthetic headline triage errors</text>',
        f'<text x="24" y="62" font-size="14">{metrics["evaluation_rows"]} evaluation headlines</text>',
    ]
    maximum = max(1, *(m[key] for m in metrics["rules"].values() for key in ("fp", "fn")))
    for i, (rule, key, label, colour) in enumerate((
        ("baseline", "fp", "Baseline · False positives", "#245778"),
        ("baseline", "fn", "Baseline · Missed items", "#245778"),
        ("regional", "fp", "Regional · False positives", "#17695d"),
        ("regional", "fn", "Regional · Missed items", "#17695d"),
    )):
        y = 96 + 38 * i
        count = metrics["rules"][rule][key]
        width = 300 * count / maximum
        lines.extend((
            f'<text x="24" y="{y + 16}" font-size="14">{label}</text>',
            f'<rect x="234" y="{y}" width="{width:g}" height="22" fill="{colour}"/>',
            f'<text x="{244 + width:g}" y="{y + 16}" font-size="14">{count}</text>',
        ))
    return "\n".join([*lines, "</g></svg>", ""])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("reports"))
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
        source = Path(directory) / "synthetic.csv"
        generate(source)
        metrics, weeks = evaluate(load(source))
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "metrics.json").write_text(json.dumps(metrics, indent=2) + "\n", encoding="utf-8")
    with (args.output / "weekly.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(("week_start", "synthetic_headlines", "expected_review", "baseline_flagged", "regional_flagged"))
        writer.writerows(weeks)
    (args.output / "errors.svg").write_text(chart(metrics), encoding="utf-8")


if __name__ == "__main__":
    main()
