# Grant & Contract Intelligence Pipeline

Independent portfolio project by Dr. Himanshu Patel (2026).

## Problem
Research grants, contracts, and enterprise documents lock critical fields inside unstructured PDFs. This project builds a pipeline that extracts those fields into validated, structured JSON records.

## Approach
- Parse PDFs with layout-aware document parsing and OCR
- Compare OCR + LLM extraction against multimodal LLM extraction
- Validate every record against a Pydantic schema before downstream use
- Benchmark on the CUAD contract dataset plus a small synthetic grant-document set

## Evaluation
- Field-level precision, recall, and F1
- Schema-validity rate
- Cost and latency per document
- Error analysis by clause/field type

## Planned stack
Python, Docling/Unstructured, PaddleOCR/Tesseract, Pydantic, FastAPI, Docker

## Status
In development. Results will be published in this repository as they are measured. Datasets and third-party tools are credited in the project documentation.
