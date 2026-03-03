"""
Simple in-memory store for extraction results (for export endpoint).
Results are kept for the lifetime of the process.
For persistence across restarts, replace with a DB (v1.1 roadmap).
"""
from __future__ import annotations
from app.models.response import QuotationResult

_store: dict[str, QuotationResult] = {}


def save(result: QuotationResult) -> None:
    _store[result.id] = result


def get(result_id: str) -> QuotationResult | None:
    return _store.get(result_id)
