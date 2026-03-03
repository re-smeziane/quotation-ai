from __future__ import annotations

import structlog
from pydantic_ai import Agent

from app.config import settings
from app.llm import get_provider
from app.models.response import AgentOutput, QuotationResult, Totals

log = structlog.get_logger()

SYSTEM_PROMPT = """You are an expert at reading commercial IT quotations and purchase orders.

Your task: extract the quote lines table from the document and return structured data.

RULES:
- columns: list of column header strings exactly as they appear
- rows: list of lists, each inner list has values in the same order as columns
- All values must be strings — convert numbers to strings, use null for empty cells
- totals: extract subtotal, tax, grand_total, currency if present — null otherwise
- confidence_score: integer 0-100
- assessment: one short sentence
- warnings: list of strings, empty list if none
"""


def build_agent() -> Agent[None, AgentOutput]:
    provider = get_provider()
    model = provider.get_model()

    return Agent(
        model=model,
        output_type=AgentOutput,
        system_prompt=SYSTEM_PROMPT,
        retries=3,
    )


async def run_extraction(
    text: str,
    filename: str,
    page_count: int | None = None,
) -> QuotationResult:
    provider = get_provider()
    agent = build_agent()

    truncated = text[: settings.max_text_chars]

    log.info(
        "agent.run_start",
        filename=filename,
        provider=provider.provider_name(),
        model=provider.model_name(),
        text_chars=len(truncated),
    )

    prompt = f"""Extract the quote lines from this document and return structured data.

Document content:
{truncated}

Remember: all row values must be strings, confidence_score must be an integer 0-100."""

    try:
        result = await agent.run(prompt)
        output: AgentOutput = result.output
    except Exception as exc:
        log.error("agent.run_failed", error=str(exc))
        raise RuntimeError(f"LLM extraction failed: {exc}") from exc

    log.info(
        "agent.run_complete",
        filename=filename,
        rows=len(output.rows),
        columns=len(output.columns),
        score=output.confidence_score,
    )

    return QuotationResult(
        filename=filename,
        provider=provider.provider_name(),
        model=provider.model_name(),
        columns=output.columns,
        rows=output.rows,
        totals=Totals(
            subtotal=output.totals.subtotal,
            tax=output.totals.tax,
            grand_total=output.totals.grand_total,
            currency=output.totals.currency,
        ),
        confidence_score=output.confidence_score,
        assessment=output.assessment,
        warnings=output.warnings,
        page_count=page_count,
    )