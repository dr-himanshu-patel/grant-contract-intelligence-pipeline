# Evaluation Report — Grant & Contract Intelligence Pipeline

60 synthetic grant documents x 8 fields, known ground truth. Two extractors x clean vs OCR-noised text.

| Condition | Precision | Recall | F1 | Schema-valid | ms/doc | $/doc (sim) |
|---|---|---|---|---|---|---|
| regex_baseline__clean | 100.0% | 74.4% | 0.853 | 5.0% | 0.051 | 0.0001 |
| regex_baseline__ocr | 98.9% | 72.9% | 0.839 | 3.3% | 0.039 | 0.0001 |
| context_aware__clean | 100.0% | 100.0% | 1.000 | 100.0% | 0.061 | 0.004 |
| context_aware__ocr | 99.4% | 99.4% | 0.994 | 100.0% | 0.05 | 0.004 |

## Per-field recall (context extractor, OCR text)

| Field | Recall |
|---|---|
| funder | 96.7% |
| program | 100.0% |
| max_amount | 100.0% |
| duration_months | 100.0% |
| deadline | 100.0% |
| eligibility | 100.0% |
| contact_email | 98.3% |
| progress_reports | 100.0% |

## Reading the results

- The regex baseline is nearly free and works until phrasing varies
  or OCR noise hits numeric fields; then recall collapses.
- The context-aware extractor costs more per document (simulated
  LLM-like pricing) and buys robustness to both.
- Schema validation catches invalid records before downstream use;
  schema-valid rate is reported separately from extraction F1
  because a complete-but-wrong record and an incomplete record
  are different operational problems.

## Limitations

- Synthetic documents with template phrasing; real grant calls and
  contracts (e.g. CUAD) are longer and less regular.
- OCR noise is simulated character confusion, not a real OCR engine.
- Costs are simulated to model the trade-off, not measured billing.
- Next step: same harness on CUAD + a real OCR/multimodal comparison.
