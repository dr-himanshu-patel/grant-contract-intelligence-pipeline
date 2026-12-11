# Abstract Overview — Grant & Contract Intelligence Pipeline

*For hiring managers and non-specialist readers. Technical detail:
[TECHNICAL_GUIDE.md](TECHNICAL_GUIDE.md). Diagrams:
[ARCHITECTURE.md](ARCHITECTURE.md).*

## The problem

Organizations sit on mountains of unstructured documents: grant calls,
contracts, claims, invoices. The useful facts — how much money, what
deadline, who is eligible — are buried in paragraphs, and every
document phrases them differently. One says "maximum award of
$50,000", another "funding up to CAD 50,000", a third buries the amount
in a table. Scanned documents add OCR errors on top: `$50,000` becomes
`$5O,OOO`. Until those facts are structured records, nobody can search,
filter, or act on them at scale.

## What I built

A small pipeline that turns grant documents into validated structured
records, and — more importantly — measures how well it does so:

1. **Documents with known answers.** 60 synthetic grant calls with
   randomized funders, amounts, deadlines, and deliberately varied
   phrasing, each also rendered with simulated OCR errors.
2. **Two extractors.** A strict pattern-matching baseline (the quick
   approach everyone tries first) and a context-aware extractor that
   handles multiple phrasings and repairs OCR confusions in numbers.
   The second is a stand-in for an LLM-based extractor.
3. **Schema validation.** Every extracted record is checked before it
   would enter a database: real dates, sensible amounts, valid emails.
   Bad records are caught and counted instead of silently stored.
4. **Field-level evaluation.** Precision, recall, and F1 per field,
   schema-valid rate, latency, and simulated cost — for clean and
   OCR-degraded text separately.

## What the numbers say

The cheap baseline extracts only **74%** of fields and produces a
fully valid record just **5%** of the time — it breaks on phrasing
variation long before OCR noise matters. The context-aware extractor
reaches **100%** recall on clean text and **99%** under OCR noise,
with every record schema-valid, at a higher simulated cost per
document. That is the real engineering trade-off in document AI:
robustness costs money, and this project puts numbers on both sides.

## Caveats

Synthetic documents, simulated OCR, simulated costs. Real contracts
are longer and less regular. The honest next step — stated in the
repo — is running the same evaluation harness on a real contract
dataset (CUAD) with a real OCR engine and an LLM extractor.

## About the author

I'm Himanshu Patel — PhD in computer vision/ML, instructor in AI &
Data Analytics at Saskatchewan Polytechnic, and a researcher who
actually reads grant calls. Third in a series of portfolio projects
focused on evaluation and guardrails around AI systems.
