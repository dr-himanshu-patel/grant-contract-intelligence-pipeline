"""Two extractors, deliberately different in sophistication.

1. RegexExtractor — the quick baseline everyone writes first. Strict
   patterns, no normalization. Breaks on varied phrasing and OCR noise.
2. ContextExtractor — keyword-context search with normalization
   (OCR confusable repair in numeric fields, multiple phrasing patterns,
   value cleanup). This is the stand-in for an LLM-based extractor:
   same interface, better robustness, higher "cost" per document.

The evaluation compares them on clean vs OCR-noised text so the
accuracy/cost trade-off is measured, not asserted.
"""
from __future__ import annotations

import re


class RegexExtractor:
    name = "regex_baseline"
    cost_per_doc = 0.0001  # simulated USD: CPU only

    def extract(self, text: str) -> dict:
        out: dict = {}
        m = re.search(r"maximum award of \$([\d,]+)", text)
        if m:
            out["max_amount"] = int(m.group(1).replace(",", ""))
        m = re.search(r"Application deadline: (\d{4}-\d{2}-\d{2})", text)
        if m:
            out["deadline"] = m.group(1)
        m = re.search(r"duration of (\d+) months", text)
        if m:
            out["duration_months"] = int(m.group(1))
        m = re.search(r"[\w.]+@[\w.]+\.ca", text)
        if m:
            out["contact_email"] = m.group(0)
        m = re.search(r"submit (\d+) progress report", text)
        if m:
            out["progress_reports"] = int(m.group(1))
        m = re.search(r"Eligible applicants are ([^.]+)\.", text)
        if m:
            out["eligibility"] = m.group(1).strip()
        first_line = text.split("\n")[0]
        if " — " in first_line:
            funder, program = first_line.split(" — ", 1)
            out["funder"] = funder.strip()
            out["program"] = program.strip()
        return out


class ContextExtractor:
    name = "context_aware"
    cost_per_doc = 0.004  # simulated USD: LLM-call-like cost

    # Repair common OCR confusions inside numeric-looking tokens only.
    _NUM_FIX = str.maketrans({"O": "0", "l": "1", "S": "5", "B": "8"})

    def _num(self, raw: str) -> int:
        return int(raw.translate(self._NUM_FIX).replace(",", ""))

    def extract(self, text: str) -> dict:
        out: dict = {}
        # Amount: several phrasings, OCR-tolerant digits.
        m = re.search(r"(?:maximum award of|funding up to CAD|grants of|"
                      r"budget per project:)\s*\$?([\d,OlSB]+)", text)
        if m:
            try:
                out["max_amount"] = self._num(m.group(1))
            except ValueError:
                pass
        # Deadline: any ISO-like date near deadline words.
        m = re.search(r"(?:deadline|submitted by|Closing date)[^0-9]*"
                      r"([0-9Ol]{4}-[0-9Ol]{2}-[0-9Ol]{2})", text)
        if m:
            out["deadline"] = m.group(1).translate(self._NUM_FIX)
        m = re.search(r"(?:duration of|funding period:|run for up to)\s*"
                      r"([\dOl]+) months", text)
        if m:
            try:
                out["duration_months"] = self._num(m.group(1))
            except ValueError:
                pass
        m = re.search(r"[\w.]+@[\w.]+\.ca", text)
        if m:
            out["contact_email"] = m.group(0)
        m = re.search(r"submit ([\dOl]+) progress report", text)
        if m:
            try:
                out["progress_reports"] = self._num(m.group(1))
            except ValueError:
                pass
        m = re.search(r"Eligible applicants are ([^.]+)\.", text)
        if m:
            out["eligibility"] = m.group(1).strip()
        first_line = text.split("\n")[0]
        if " — " in first_line:
            funder, program = first_line.split(" — ", 1)
            out["funder"] = funder.strip()
            out["program"] = program.strip()
        return out
