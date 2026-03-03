"""
core/webhook.py
Async fire-and-forget webhook dispatcher.
Signs payload with HMAC-SHA256, retries up to 3 times.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json

import httpx
import structlog

from app.config import settings

log = structlog.get_logger()

MAX_ATTEMPTS = 3
RETRY_DELAYS = [2, 8]  # seconds between retries
TIMEOUT = 10.0


def _sign(payload: bytes) -> str:
    """Generate HMAC-SHA256 signature for the payload."""
    secret = settings.webhook_secret.encode()
    digest = hmac.new(secret, payload, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


async def dispatch(url: str, data: dict) -> None:
    """
    Fire-and-forget: POST data to url with signature header.
    Retries on failure. Does not raise — logs errors instead.
    """
    payload = json.dumps(data, default=str).encode()
    signature = _sign(payload)
    headers = {
        "Content-Type": "application/json",
        "X-QuotationAI-Signature": signature,
        "User-Agent": "QuotationAI/1.0",
    }

    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            async with httpx.AsyncClient(timeout=TIMEOUT) as client:
                resp = await client.post(url, content=payload, headers=headers)
                if resp.is_success:
                    log.info("webhook.success", url=url, attempt=attempt, status=resp.status_code)
                    return
                log.warning(
                    "webhook.non_2xx",
                    url=url,
                    attempt=attempt,
                    status=resp.status_code,
                )
        except Exception as exc:
            log.error("webhook.error", url=url, attempt=attempt, error=str(exc))

        if attempt < MAX_ATTEMPTS:
            delay = RETRY_DELAYS[attempt - 1]
            log.info("webhook.retry", url=url, next_attempt=attempt + 1, delay=delay)
            await asyncio.sleep(delay)

    log.error("webhook.exhausted", url=url, attempts=MAX_ATTEMPTS)


def fire(url: str, data: dict) -> None:
    """Schedule the webhook dispatch as a background task (non-blocking)."""
    asyncio.create_task(dispatch(url, data))
