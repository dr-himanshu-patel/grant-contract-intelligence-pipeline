# Dev notes

## 2026-12-10
- Chose grant documents because I actually read these for SHRF work.
  Fields picked from what I filter on: funder, amount, deadline,
  eligibility, duration.
- Phrasing variants turned out to be the whole game. Regex baseline
  recall 74% on clean text, and per-field recall shows amount/deadline/
  duration (the fields with variants) are where it dies.
- Schema-valid rate is the number I did not expect to care about:
  baseline 5%. A record missing one field still needs a human, so
  field F1 alone overstates how automated you are.
- OCR repair only inside numeric tokens. Repairing free text would
  corrupt words ("rn" -> "m" everywhere). Obvious in hindsight.
- Costs are simulated. I want the trade-off visible in the report,
  but nobody should quote $0.004/doc as a real price.
- TODO: CUAD contracts, real OCR engine, LLM extractor behind the same
  interface, per-field confidence + review queue, PDF input API.
