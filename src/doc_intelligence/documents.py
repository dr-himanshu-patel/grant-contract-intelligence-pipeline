"""Synthetic grant/contract documents with known ground truth.

I generate the documents from templates with randomized values and
varied phrasing, so the correct extraction is known exactly and the
evaluation is honest. Real grant calls and contracts are messier —
that limitation is stated in the evaluation report.

Each document is rendered twice:
- clean text (what a good PDF text layer gives you)
- OCR-noised text (character confusions like 0/O, 1/l, rn/m), to
  simulate scanned documents

Comparing extractor performance on clean vs noised text is the
stand-in for the OCR-vs-multimodal-LLM trade-off in a production
version. TODO: run the same harness on CUAD contracts.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field

FUNDERS = ["Prairie Health Research Fund", "Northern Innovation Council",
           "Canadian Applied Science Foundation", "Western AgriTech Alliance",
           "Digital Futures Granting Agency"]
PROGRAMS = ["Align Grant", "Solutions Innovation Award", "Seed Funding Stream",
            "Applied Research Grant", "Community Impact Fund"]
ELIGIBILITY = ["university and college researchers",
               "registered non-profit organizations",
               "small and medium enterprises",
               "health authority research teams"]


@dataclass
class Document:
    doc_id: str
    clean_text: str
    ocr_text: str
    truth: dict = field(default_factory=dict)


def _ocr_noise(text: str, rng: random.Random, rate: float = 0.02) -> str:
    swaps = {"0": "O", "1": "l", "5": "S", "8": "B", "rn": "m", "cl": "d"}
    out = []
    i = 0
    while i < len(text):
        pair = text[i:i + 2]
        if pair in swaps and rng.random() < rate * 5:
            out.append(swaps[pair])
            i += 2
            continue
        ch = text[i]
        if ch in swaps and rng.random() < rate:
            out.append(swaps[ch])
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def make_document(seed: int) -> Document:
    rng = random.Random(seed)
    funder = rng.choice(FUNDERS)
    program = rng.choice(PROGRAMS)
    amount = rng.choice([10000, 25000, 50000, 75000, 100000, 150000])
    duration = rng.choice([12, 18, 24, 36])
    year = rng.choice([2027, 2028])
    month = rng.randint(1, 12)
    day = rng.randint(1, 28)
    deadline = f"{year}-{month:02d}-{day:02d}"
    eligibility = rng.choice(ELIGIBILITY)
    email = f"grants@{funder.split()[0].lower()}fund.example.ca"
    reports = rng.choice([1, 2, 4])

    # Varied phrasing on purpose: the same field stated different ways is
    # where naive extraction breaks.
    amount_phrase = rng.choice([
        f"maximum award of ${amount:,}",
        f"funding up to CAD {amount:,}",
        f"grants of ${amount:,} are available",
        f"total budget per project: ${amount:,}",
    ])
    deadline_phrase = rng.choice([
        f"Application deadline: {deadline}",
        f"Applications must be submitted by {deadline}",
        f"Closing date for proposals is {deadline}",
    ])
    duration_phrase = rng.choice([
        f"project duration of {duration} months",
        f"funding period: {duration} months",
        f"projects may run for up to {duration} months",
    ])

    text = (
        f"{funder} — {program}\n\n"
        f"The {funder} invites proposals under the {program}. "
        f"This call offers a {amount_phrase} over a {duration_phrase}. "
        f"Eligible applicants are {eligibility}. "
        f"{deadline_phrase}. "
        f"Successful applicants must submit {reports} progress report(s) "
        f"during the funding period. "
        f"Questions can be sent to {email}. "
        f"Late or incomplete applications will not be reviewed."
    )
    truth = {
        "funder": funder,
        "program": program,
        "max_amount": amount,
        "duration_months": duration,
        "deadline": deadline,
        "eligibility": eligibility,
        "contact_email": email,
        "progress_reports": reports,
    }
    return Document(doc_id=f"doc-{seed}", clean_text=text,
                    ocr_text=_ocr_noise(text, rng), truth=truth)


def make_corpus(n: int = 60, seed_base: int = 5000) -> list[Document]:
    return [make_document(seed_base + i) for i in range(n)]
