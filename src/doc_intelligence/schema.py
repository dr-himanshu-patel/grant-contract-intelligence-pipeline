"""Schema validation: the guardrail between extraction and downstream.

Extractors (especially LLM-based ones) occasionally produce values that
look plausible but are invalid: impossible dates, negative amounts,
malformed emails. Validating every record before it enters a database
turns silent data corruption into a visible, countable failure.
"""
from __future__ import annotations

import re
from datetime import date

FIELDS = ["funder", "program", "max_amount", "duration_months",
          "deadline", "eligibility", "contact_email", "progress_reports"]


def validate(record: dict) -> list[str]:
    """Return a list of validation errors; empty means valid."""
    errors: list[str] = []
    for field_name in FIELDS:
        if field_name not in record:
            errors.append(f"missing:{field_name}")
    amount = record.get("max_amount")
    if amount is not None and not (isinstance(amount, int) and 0 < amount <= 10_000_000):
        errors.append("invalid:max_amount")
    duration = record.get("duration_months")
    if duration is not None and not (isinstance(duration, int) and 1 <= duration <= 120):
        errors.append("invalid:duration_months")
    deadline = record.get("deadline")
    if deadline is not None:
        try:
            y, m, d = (int(x) for x in deadline.split("-"))
            date(y, m, d)
        except (ValueError, AttributeError):
            errors.append("invalid:deadline")
    email = record.get("contact_email")
    if email is not None and not re.fullmatch(r"[\w.]+@[\w.]+\.[a-z]{2,}", email):
        errors.append("invalid:contact_email")
    reports = record.get("progress_reports")
    if reports is not None and not (isinstance(reports, int) and 0 <= reports <= 52):
        errors.append("invalid:progress_reports")
    return errors
