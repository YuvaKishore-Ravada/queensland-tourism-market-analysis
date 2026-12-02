import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

from briefing import Article, evaluate, flags, load
from synthetic import CUTOFF, generate


class BriefingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "synthetic.csv"

    def test_evaluation_and_weekly_reconciliation(self):
        generate(self.path)
        articles = load(self.path)
        metrics, weeks = evaluate(articles)
        self.assertEqual(len(articles), 20)
        self.assertEqual(metrics["evaluation_rows"], 16)
        for name, column, expected in (
            ("baseline", 3, (2, 3, 6, 5)),
            ("regional", 4, (7, 0, 1, 8)),
        ):
            found = metrics["rules"][name]
            self.assertEqual(tuple(found[key] for key in ("tp", "fp", "fn", "tn")), expected)
            self.assertEqual(sum(row[column] for row in weeks), found["tp"] + found["fp"])
        self.assertEqual([row[:3] for row in weeks], [
            ("2025-02-03", 14, 7), ("2025-02-10", 2, 1)
        ])

    def test_regional_scope_and_context(self):
        self.assertEqual(flags("sydney beach closed"), (1, 0))
        self.assertEqual(flags("gold coast beach closure lifted"), (1, 0))
        self.assertEqual(flags("noosa shark sighting"), (0, 1))

    def test_identical_id_deduplicates_and_conflict_fails(self):
        generate(self.path)
        row = self.path.read_text().splitlines()[1]
        with self.path.open("a") as file:
            file.write(row + "\n")
        self.assertEqual(len(load(self.path)), 20)
        with self.path.open("a") as file:
            file.write(row[:-1] + "0\n")
        with self.assertRaisesRegex(ValueError, "Conflicting ID"):
            load(self.path)

    def test_rejects_evaluation_headline_overlap(self):
        with self.assertRaisesRegex(ValueError, "headline overlap"):
            evaluate([
                Article(CUTOFF - timedelta(days=1), "same headline", 0),
                Article(CUTOFF, "same headline", 0),
            ])

    def test_invalid_csv_record_fails(self):
        self.path.write_text("id,published,headline,review_needed\na,2025-02-03,sample,2\n")
        with self.assertRaisesRegex(ValueError, "Invalid record"):
            load(self.path)

    def test_undefined_precision_and_recall(self):
        metrics, _ = evaluate([Article(CUTOFF, "cafe opens", 0)])
        for rule in metrics["rules"].values():
            self.assertIsNone(rule["precision"])
            self.assertIsNone(rule["recall"])
