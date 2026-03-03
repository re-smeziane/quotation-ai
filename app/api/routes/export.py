from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response

from app.api.deps import require_api_key
from app.core import store
from app.core.exporter import to_csv, to_excel

router = APIRouter()


@router.get(
    "/export/{result_id}",
    summary="Export extracted quote lines as Excel or CSV",
    description="Download a previously analyzed quotation as .xlsx or .csv. Use the `id` from the /analyze response.",
    tags=["Export"],
)
async def export(
    result_id: str,
    format: str = Query(default="xlsx", pattern="^(xlsx|csv)$", description="Export format: xlsx or csv"),
    _key: str = Depends(require_api_key),
) -> Response:
    result = store.get(result_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Result '{result_id}' not found. Results are stored in memory — re-analyze if the server restarted.",
        )

    safe_name = result.filename.rsplit(".", 1)[0].replace(" ", "_")

    if format == "xlsx":
        content = to_excel(result)
        return Response(
            content=content,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": f'attachment; filename="{safe_name}_quotation.xlsx"'},
        )

    # CSV
    content = to_csv(result)
    return Response(
        content=content,
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_quotation.csv"'},
    )
