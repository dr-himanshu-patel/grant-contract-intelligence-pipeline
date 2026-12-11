"""Demo: extract one document with both extractors and compare.

Usage:
    PYTHONPATH=src python -m doc_intelligence.cli --seed 5007
    PYTHONPATH=src python -m doc_intelligence.cli --seed 5007 --ocr
"""
from __future__ import annotations

import argparse
import json

from .documents import make_document
from .extractors import ContextExtractor, RegexExtractor
from .schema import validate


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=5007)
    parser.add_argument("--ocr", action="store_true",
                        help="use the OCR-noised version of the document")
    args = parser.parse_args()

    doc = make_document(args.seed)
    text = doc.ocr_text if args.ocr else doc.clean_text
    print(f"--- {doc.doc_id} ({'OCR' if args.ocr else 'clean'}) ---")
    print(text)
    print("\nGround truth:")
    print(json.dumps(doc.truth, indent=2))
    for extractor in (RegexExtractor(), ContextExtractor()):
        record = extractor.extract(text)
        errors = validate(record)
        print(f"\n{extractor.name}:")
        print(json.dumps(record, indent=2))
        print(f"schema errors: {errors if errors else 'none'}")


if __name__ == "__main__":
    main()
