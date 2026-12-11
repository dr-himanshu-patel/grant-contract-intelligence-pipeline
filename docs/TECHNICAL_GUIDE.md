# Technical Guide — Grant & Contract Intelligence Pipeline

*Engineering deep-dive. Short version: [ABSTRACT_OVERVIEW.md](ABSTRACT_OVERVIEW.md).
Diagrams: [ARCHITECTURE.md](ARCHITECTURE.md).*

## 1. Problem framing

Document extraction looks easy until phrasing varies. A regex for
"maximum award of $X" works on the first document and silently misses
"funding up to CAD X" on the second. Silent misses are the dangerous
kind: the database looks complete and is not. This project measures
that failure mode directly, then shows what a more robust extractor
buys and what it costs.

## 2. Synthetic corpus design

`documents.py` generates 60 grant calls from templates:

- Randomized funder, program, amount, duration, deadline, eligibility,
  contact email, reporting count — stored as ground truth.
- **Phrasing variants** per field (4 ways to state the amount, 3 for
  deadline, 3 for duration). This is the main difficulty knob.
- **OCR noise model**: character confusions (0↔O, 1↔l, 5↔S, 8↔B,
  rn→m, cl→d) at a low rate, applied to produce a second version of
  each document. Crude compared with a real OCR engine, but it hits
  exactly the fields that matter — numbers and dates.

Synthetic data is a deliberate v1 choice: exact ground truth, no
licensing issues, reproducible seeds. The cost is realism, which the
limitations section owns.

## 3. Extractors

**RegexExtractor** — one strict pattern per field. This is the honest
baseline: what you get in an afternoon. Cost model: ~$0.0001/doc.

**ContextExtractor** — keyword-context patterns covering the phrasing
variants, plus OCR-confusable repair restricted to numeric tokens
(translating O→0, l→1, S→5, B→8 only inside matched number strings,
never in free text where it would corrupt words). Cost model:
$0.004/doc, simulating an LLM call. Same `extract(text) -> dict`
interface, so a real LLM extractor drops in without touching
validation or evaluation.

## 4. Schema validation as a guardrail

`schema.py` validates completeness and value sanity: positive bounded
amounts, real calendar dates, email format, plausible durations and
report counts. Two distinct failure classes fall out:

- **Missing fields** — extractor found nothing (recall problem).
- **Invalid fields** — extractor found something wrong (precision /
  hallucination problem).

Reporting schema-valid rate separately from F1 matters operationally:
a pipeline that produces 95% F1 but only 5% complete valid records
(the regex baseline here) still needs a human touching almost every
document.

## 5. Evaluation methodology

Field-level scoring over 60 docs × 8 fields, four conditions
(2 extractors × clean/OCR):

| Condition | P | R | F1 | Schema-valid |
|---|---|---|---|---|
| Regex, clean | 100% | 74% | 0.853 | 5% |
| Regex, OCR | 99% | 73% | 0.839 | 3% |
| Context, clean | 100% | 100% | 1.000 | 100% |
| Context, OCR | 99% | 99% | 0.994 | 100% |

Per-field recall for the baseline shows where it dies: amount 25%,
deadline 30%, duration 40% — exactly the fields with phrasing variants.
Fields stated one way (eligibility, email, reports) stay at 100%.
That pattern is the lesson: **extraction robustness is mostly about
phrasing coverage, not model size**, at least until documents get
structurally complex.

Latency is ~0.05 ms/doc for both extractors locally; the simulated
cost difference (40×) is the trade-off that matters at scale, which
is why cost is modelled explicitly instead of ignored.

## 6. Running it

```bash
PYTHONPATH=src python -m doc_intelligence.cli --seed 5007
PYTHONPATH=src python -m doc_intelligence.cli --seed 5007 --ocr
PYTHONPATH=src python -m doc_intelligence.evaluate
PYTHONPATH=src python -m unittest discover tests -v
```

Standard library only, Python 3.10+.

## 7. Limitations and next steps

- Template documents are far more regular than real grant calls or
  contracts. Expect recall to drop on CUAD; the harness is ready for it.
- OCR noise is simulated; a real OCR engine (or multimodal LLM reading
  page images) is the production comparison that matters.
- No tables, no multi-page layout, no cross-references — all common in
  real contracts.
- Next: CUAD evaluation, real OCR vs multimodal LLM extraction,
  per-field confidence with a human review queue, then a small API
  that accepts a PDF and returns a validated record.
