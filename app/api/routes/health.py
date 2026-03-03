from fastapi import APIRouter
from app.config import settings
from app.models.response import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health() -> HealthResponse:
    """Health check — no auth required."""
    return HealthResponse(
        status="ok",
        provider=settings.llm_provider,
        model=settings.resolved_model,
        version=settings.version,
    )
