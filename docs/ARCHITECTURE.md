# Architecture — Grant & Contract Intelligence Pipeline

Diagrams are Mermaid; GitHub renders them natively.

## 1. System block diagram

```mermaid
flowchart TB
    subgraph Input["Documents"]
        CLEAN["Clean text<br/>(PDF text layer)"]
        OCR["OCR-noised text<br/>(scanned documents)"]
    end

    subgraph Extract["Extraction"]
        REGEX["Regex baseline<br/>strict patterns, ~free"]
        CONTEXT["Context-aware extractor<br/>phrasings + OCR repair<br/>(LLM stand-in)"]
    end

    SCHEMA{"Schema validation<br/>dates, amounts, emails"}
    DB[("Structured records<br/>database-ready")]
    REVIEW["Human review queue<br/>invalid / incomplete"]
    EVAL["Evaluation harness<br/>P/R/F1 per field, cost, latency"]

    CLEAN --> REGEX
    CLEAN --> CONTEXT
    OCR --> REGEX
    OCR --> CONTEXT
    REGEX --> SCHEMA
    CONTEXT --> SCHEMA
    SCHEMA -->|"valid"| DB
    SCHEMA -->|"invalid"| REVIEW
    EVAL -->|"ground-truth comparison"| Extract
```

## 2. Extraction flowchart

```mermaid
flowchart TD
    A["Document text"] --> B["Find field candidates<br/>by keyword context"]
    B --> C["Normalize values<br/>repair OCR confusables<br/>in numeric fields"]
    C --> D["Assemble record<br/>8 fields"]
    D --> E{"Schema valid?"}
    E -->|"Yes"| F["Store structured record"]
    E -->|"No"| G["Flag errors<br/>missing / invalid fields"]
    G --> H["Human review"]
```

## 3. Sequence diagram

```mermaid
sequenceDiagram
    participant D as Document Source
    participant X as Context Extractor
    participant V as Schema Validator
    participant DB as Records Store
    participant H as Human Reviewer

    D->>X: Grant call text (OCR version)
    X->>X: Match amount/deadline/duration phrasings
    X->>X: Repair $5O,OOO -> 50000, dates, counts
    X-->>V: Record {funder, amount, deadline, ...}
    V->>V: Check types, date validity, email format
    alt valid
        V->>DB: Store record
    else invalid
        V->>H: Queue with error list
        H-->>DB: Corrected record
    end
```

## 4. Component map

| Component | File | Responsibility |
|---|---|---|
| Documents | `src/doc_intelligence/documents.py` | Synthetic grant docs, phrasing variants, OCR noise, ground truth |
| Extractors | `src/doc_intelligence/extractors.py` | Regex baseline vs context-aware extractor |
| Schema | `src/doc_intelligence/schema.py` | Record validation rules |
| Evaluation | `src/doc_intelligence/evaluate.py` | Field P/R/F1, schema-valid rate, cost/latency, report |
| CLI | `src/doc_intelligence/cli.py` | Side-by-side extraction demo |
| Tests | `tests/test_extraction.py` | Ordering, OCR robustness, schema tests |

## 5. Production evolution path

```mermaid
flowchart LR
    V1["v1 (this repo)<br/>synthetic docs<br/>rule-based extractors<br/>simulated OCR/cost"]
    V2["v2<br/>CUAD contracts<br/>real OCR engine<br/>LLM extractor"]
    V3["v3<br/>multimodal LLM<br/>confidence per field<br/>review UI + database"]
    V1 --> V2 --> V3
```

The schema, evaluation harness, and review-queue design stay constant;
only the document source and extractor implementation change.
