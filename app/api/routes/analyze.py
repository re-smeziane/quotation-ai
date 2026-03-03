from __future__ import annotations

import structlog
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status

from app.api.deps import require_api_key
from app.config import settings
from app.core import store
from app.core.agent import run_extraction
from app.core.extractor import ALLOWED_EXTENSIONS, extract_text, get_extension
from app.core.webhook import fire
from app.models.response import QuotationResult

log = structlog.get_logger()
router = APIRouter()


@router.post(
    "/analyze",
    response_model=QuotationResult,
    summary="Extract quote lines from a quotation file",
    description=(
        "Upload a PDF, Excel, or Word quotation file. "
        "Returns structured quote lines with confidence score and totals. "
        "Optionally provide a webhook_url to receive the result asynchronously."
    ),
    tags=["Extraction"],
)
async def analyze(
    file: UploadFile = File(..., description="Quotation file (.pdf, .xlsx, .xls, .docx, .doc)"),
    webhook_url: str | None = Form(default=None, description="Optional callback URL."),
    _key: str = Depends(require_api_key),
) -> QuotationResult:
    # ── Validate extension ────────────────────────────────────────────────────
    ext = get_extension(file.filename or "unknown")
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Unsupported format: .{ext}. Accepted: {', '.join(sorted(ALLOWED_EXTENSIONS))}.",
        )

    # ── Read & validate size ──────────────────────────────────────────────────
    file_bytes = await file.read()
    max_bytes = settings.max_file_size_mb * 1024 * 1024
    if len(file_bytes) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Maximum allowed size is {settings.max_file_size_mb} MB.",
        )

    log.info("analyze.received", filename=file.filename, size_kb=len(file_bytes) // 1024)

    # ── Extract text ──────────────────────────────────────────────────────────
    try:
        text, page_count = extract_text(file_bytes, file.filename or "file")
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))
    except Exception as exc:
        log.error("analyze.extraction_failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to extract text from the file.",
        )

    if not text.strip():
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No text could be extracted from this file.",
        )

    # ── Run LLM agent ─────────────────────────────────────────────────────────
    try:
        result = await run_extraction(text, file.filename or "file", page_count)
    except RuntimeError as exc:
        log.error("analyze.agent_failed", error=str(exc))
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        )

    # ── Persist for export ────────────────────────────────────────────────────
    store.save(result)

    # ── Fire webhook if requested ─────────────────────────────────────────────
    if webhook_url:
        fire(webhook_url, result.model_dump(mode="json"))
        log.info("analyze.webhook_scheduled", url=webhook_url)

    return result
