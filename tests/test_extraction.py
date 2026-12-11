"""Tests: extraction quality ordering, schema validation, OCR robustness.

Run: PYTHONPATH=src python -m unittest discover tests -v
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from doc_intelligence import ContextExtractor, RegexExtractor, make_corpus, validate
from doc_intelligence.evaluate import run_evaluation


class TestExtraction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs = make_corpus(40)
        cls.metrics = run_evaluation(40)["conditions"]

    def test_context_extractor_beats_regex_on_ocr(self):
        self.assertGreater(self.metrics["context_aware__ocr"]["f1"],
                           self.metrics["regex_baseline__ocr"]["f1"])

    def test_context_extractor_strong_on_clean_text(self):
        self.assertGreaterEqual(self.metrics["context_aware__clean"]["recall"], 0.9)

    def test_ocr_noise_hurts_regex_more(self):
        regex_drop = (self.metrics["regex_baseline__clean"]["recall"]
                      - self.metrics["regex_baseline__ocr"]["recall"])
        context_drop = (self.metrics["context_aware__clean"]["recall"]
                        - self.metrics["context_aware__ocr"]["recall"])
        self.assertGreater(regex_drop, context_drop)

    def test_schema_validation_catches_bad_records(self):
        bad = {"funder": "X", "program": "Y", "max_amount": -5,
               "duration_months": 12, "deadline": "2027-13-40",
               "eligibility": "anyone", "contact_email": "not-an-email",
               "progress_reports": 2}
        errors = validate(bad)
        self.assertIn("invalid:max_amount", errors)
        self.assertIn("invalid:deadline", errors)
        self.assertIn("invalid:contact_email", errors)

    def test_missing_fields_reported(self):
        errors = validate({"funder": "X"})
        self.assertTrue(any(e.startswith("missing:") for e in errors))


if __name__ == "__main__":
    unittest.main()
