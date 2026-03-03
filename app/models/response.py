from __future__ import annotations
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, Field, HttpUrl, field_validator


# ── Request ───────────────────────────────────────────────────────────────────

class AnalyzeRequest(BaseModel):
    """Parsed from multipart form — file is handled separately by FastAPI."""
    webhook_url: str | None = Field(
        default=None,
        description="Optional URL to POST the result to after extraction.",
    )


# ── Response ──────────────────────────────────────────────────────────────────

class Totals(BaseModel):
    subtotal: float | None = Field(default=None, description="Subtotal before tax.")
    tax: float | None = Field(default=None, description="Tax amount.")
    grand_total: float | None = Field(default=None, description="Grand total.")
    currency: str | None = Field(default=None, description="3-letter currency code.")


class QuotationResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    filename: str
    provider: str
    model: str

    # Extracted data
    columns: list[str] = Field(description="Column headers as found in the document.")
    rows: list[list[Any]] = Field(description="Data rows aligned with columns.")
    totals: Totals = Field(default_factory=Totals)

    # Quality
    confidence_score: int = Field(ge=0, le=100)
    assessment: str
    warnings: list[str] = Field(default_factory=list)

    # Metadata
    page_count: int | None = None
    extracted_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    model_config = {"json_encoders": {datetime: lambda v: v.isoformat()}}


class ErrorResponse(BaseModel):
    detail: str


class HealthResponse(BaseModel):
    status: str = "ok"
    provider: str
    model: str
    version: str


# ── Internal agent output schema ──────────────────────────────────────────────
# Pydantic AI will enforce this structure on the LLM output.

class AgentTotals(BaseModel):
    subtotal: float | None = None
    tax: float | None = None
    grand_total: float | None = None
    currency: str | None = None


class AgentOutput(BaseModel):
    model_config = {"extra": "ignore"}
    
    columns: list[str] = Field(default_factory=list)
    rows: list[list[Any]] = Field(default_factory=list)
    totals: AgentTotals = Field(default_factory=AgentTotals)
    confidence_score: int = Field(default=70, ge=0, le=100)
    assessment: str = Field(default="Extraction completed.")
    warnings: list[str] = Field(default_factory=list)