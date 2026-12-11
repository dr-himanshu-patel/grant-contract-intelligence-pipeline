# Grant & Contract Intelligence Pipeline

Most enterprise data is locked in documents — grant calls, contracts,
invoices. I work with research grants, so I built this around a
question I actually face: can I turn a pile of grant documents into
clean, structured records (funder, amount, deadline, eligibility…)
that I can filter, sort, and trust?

> **Read first:** [Abstract Overview](docs/ABSTRACT_OVERVIEW.md) ·
> [Technical Guide](docs/TECHNICAL_GUIDE.md) ·
> [Architecture & Diagrams](docs/ARCHITECTURE.md) ·
> [Evaluation Report](reports/evaluation.md) · [Dev Notes](NOTES.md)

## What it does

- Generates 60 synthetic grant documents with known ground truth,
  varied phrasing ("maximum award of $50,000" vs "funding up to
  CAD 50,000"), and an OCR-noised version of each
- Extracts 8 structured fields with two extractors:
  a strict **regex baseline** and a **context-aware extractor**
  (multiple phrasings + OCR-confusable repair in numeric fields)
- **Validates every record against a schema** before it would enter
  a database — impossible dates and malformed values are caught and
  counted, not silently stored
- Evaluates field-level precision/recall/F1, schema-valid rate,
  latency, and simulated cost across clean vs OCR text

## Results

| Condition | Precision | Recall | F1 | Schema-valid |
|---|---|---|---|---|
| Regex, clean text | 100% | 74% | 0.853 | 5% |
| Regex, OCR text | 99% | 73% | 0.839 | 3% |
| Context-aware, clean | 100% | 100% | 1.000 | 100% |
| Context-aware, OCR | 99% | 99% | 0.994 | 100% |

The regex baseline fails mostly on *phrasing variation*, not noise —
it only knows one way of saying each field. The context-aware
extractor costs more per document (simulated LLM-like pricing) and
buys robustness to both phrasing and OCR errors. That trade-off is
the point of the project, and it is measured per field in the
[evaluation report](reports/evaluation.md).

Caveats: synthetic template documents, simulated OCR noise and costs.
Next step is the same harness on real contracts (CUAD). See
[limitations](docs/TECHNICAL_GUIDE.md#7-limitations-and-next-steps).

## Quick start

No third-party packages required (Python 3.10+).

```bash
PYTHONPATH=src python -m doc_intelligence.cli --seed 5007
PYTHONPATH=src python -m doc_intelligence.cli --seed 5007 --ocr
PYTHONPATH=src python -m doc_intelligence.evaluate
PYTHONPATH=src python -m unittest discover tests -v
```

## Repository layout

```
src/doc_intelligence/
  documents.py   Synthetic grant documents + OCR noise + ground truth
  extractors.py  Regex baseline vs context-aware extractor
  schema.py      Record validation (the downstream guardrail)
  evaluate.py    Precision/recall/F1, schema validity, cost, report
  cli.py         Extract one document with both extractors
docs/            Abstract overview, technical guide, architecture diagrams
reports/         Generated evaluation report (Markdown + JSON)
tests/           Extractor ordering, OCR robustness, schema tests
```

## Notes / TODO

- Context extractor is a rule-based stand-in for an LLM extractor;
  same interface, so swapping in a model call is a small change.
- Run the harness on CUAD contracts and a real OCR engine.
- Add confidence scores per field and a human review queue for
  low-confidence records.

## License

MIT
