"""Evaluation: field-level precision/recall/F1, schema validity, cost.

Four conditions: {regex, context} extractor x {clean, OCR-noised} text.
That grid is the whole point — it shows what robustness costs and what
OCR noise destroys, per field, instead of one blended accuracy number.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .documents import make_corpus
from .extractors import ContextExtractor, RegexExtractor
from .schema import FIELDS, validate


def _score_condition(extractor, docs, text_attr: str) -> dict:
    tp = fp = fn = 0
    per_field: dict[str, dict[str, int]] = {
        f: {"tp": 0, "fp": 0, "fn": 0} for f in FIELDS}
    valid_records = 0
    start = time.perf_counter()
    for doc in docs:
        record = extractor.extract(getattr(doc, text_attr))
        if not validate(record):
            valid_records += 1
        for f in FIELDS:
            truth, got = doc.truth.get(f), record.get(f)
            if got is not None and got == truth:
                tp += 1; per_field[f]["tp"] += 1
            elif got is not None and got != truth:
                fp += 1; fn += 1
                per_field[f]["fp"] += 1; per_field[f]["fn"] += 1
            elif got is None:
                fn += 1; per_field[f]["fn"] += 1
    elapsed_ms = (time.perf_counter() - start) * 1000
    precision = tp / max(tp + fp, 1)
    recall = tp / max(tp + fn, 1)
    f1 = 2 * precision * recall / max(precision + recall, 1e-9)
    return {
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "schema_valid_rate": round(valid_records / len(docs), 3),
        "latency_ms_per_doc": round(elapsed_ms / len(docs), 3),
        "simulated_cost_per_doc_usd": extractor.cost_per_doc,
        "per_field_recall": {
            f: round(v["tp"] / max(v["tp"] + v["fn"], 1), 3)
            for f, v in per_field.items()
        },
    }


def run_evaluation(n_docs: int = 60) -> dict:
    docs = make_corpus(n_docs)
    conditions = {}
    for extractor in (RegexExtractor(), ContextExtractor()):
        for label, attr in (("clean", "clean_text"), ("ocr", "ocr_text")):
            conditions[f"{extractor.name}__{label}"] = _score_condition(
                extractor, docs, attr)
    return {"documents": n_docs, "fields_per_doc": len(FIELDS),
            "conditions": conditions}


def write_report(metrics: dict, out_dir: str = "reports") -> Path:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    (out / "evaluation.json").write_text(json.dumps(metrics, indent=2))
    lines = [
        "# Evaluation Report — Grant & Contract Intelligence Pipeline",
        "",
        f"{metrics['documents']} synthetic grant documents x "
        f"{metrics['fields_per_doc']} fields, known ground truth. "
        "Two extractors x clean vs OCR-noised text.",
        "",
        "| Condition | Precision | Recall | F1 | Schema-valid | ms/doc | $/doc (sim) |",
        "|---|---|---|---|---|---|---|",
    ]
    for name, c in metrics["conditions"].items():
        lines.append(
            f"| {name} | {c['precision']:.1%} | {c['recall']:.1%} | "
            f"{c['f1']:.3f} | {c['schema_valid_rate']:.1%} | "
            f"{c['latency_ms_per_doc']} | {c['simulated_cost_per_doc_usd']} |")
    lines += ["", "## Per-field recall (context extractor, OCR text)", "",
              "| Field | Recall |", "|---|---|"]
    for f, r in metrics["conditions"]["context_aware__ocr"]["per_field_recall"].items():
        lines.append(f"| {f} | {r:.1%} |")
    lines += [
        "",
        "## Reading the results",
        "",
        "- The regex baseline is nearly free and works until phrasing varies",
        "  or OCR noise hits numeric fields; then recall collapses.",
        "- The context-aware extractor costs more per document (simulated",
        "  LLM-like pricing) and buys robustness to both.",
        "- Schema validation catches invalid records before downstream use;",
        "  schema-valid rate is reported separately from extraction F1",
        "  because a complete-but-wrong record and an incomplete record",
        "  are different operational problems.",
        "",
        "## Limitations",
        "",
        "- Synthetic documents with template phrasing; real grant calls and",
        "  contracts (e.g. CUAD) are longer and less regular.",
        "- OCR noise is simulated character confusion, not a real OCR engine.",
        "- Costs are simulated to model the trade-off, not measured billing.",
        "- Next step: same harness on CUAD + a real OCR/multimodal comparison.",
    ]
    path = out / "evaluation.md"
    path.write_text("\n".join(lines) + "\n")
    return path


if __name__ == "__main__":
    m = run_evaluation()
    p = write_report(m)
    print(json.dumps(m, indent=2))
    print(f"\nReport written to {p}")
