"""
core/exporter.py
Converts a QuotationResult into Excel (.xlsx) or CSV bytes.
All in-memory — no temp files written to disk.
"""
from __future__ import annotations

import csv
import io

from app.models.response import QuotationResult


def to_csv(result: QuotationResult) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(result.columns)
    for row in result.rows:
        writer.writerow(row)
    return buf.getvalue().encode("utf-8-sig")  # utf-8-sig for Excel compatibility


def to_excel(result: QuotationResult) -> bytes:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Quote Lines"

    # Brand colors
    HEADER_FILL = PatternFill("solid", fgColor="dfebff")   # --secondary1
    TOTAL_FILL  = PatternFill("solid", fgColor="dbfecf")   # --primary
    HEADER_FONT = Font(bold=True, color="464646", name="Arial", size=11)
    BODY_FONT   = Font(color="464646", name="Arial", size=10)
    TOTAL_FONT  = Font(bold=True, color="464646", name="Arial", size=10)
    BORDER_SIDE = Side(style="thin", color="e8e8e8")
    CELL_BORDER = Border(
        left=BORDER_SIDE, right=BORDER_SIDE,
        top=BORDER_SIDE,  bottom=BORDER_SIDE,
    )

    # Header row
    for col_idx, col_name in enumerate(result.columns, start=1):
        cell = ws.cell(row=1, column=col_idx, value=col_name)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = CELL_BORDER

    # Data rows
    for row_idx, row in enumerate(result.rows, start=2):
        for col_idx, value in enumerate(row, start=1):
            cell = ws.cell(row=row_idx, column=col_idx, value=value)
            cell.font = BODY_FONT
            cell.alignment = Alignment(vertical="center")
            cell.border = CELL_BORDER

    # Totals section (2 rows gap)
    if result.totals:
        t = result.totals
        total_row = len(result.rows) + 3
        totals_data = []
        if t.subtotal is not None:
            totals_data.append(("Subtotal", t.subtotal))
        if t.tax is not None:
            totals_data.append(("Tax", t.tax))
        if t.grand_total is not None:
            currency = f" ({t.currency})" if t.currency else ""
            totals_data.append((f"Grand Total{currency}", t.grand_total))

        for label, value in totals_data:
            label_col = max(1, len(result.columns) - 1)
            lc = ws.cell(row=total_row, column=label_col, value=label)
            lc.font = TOTAL_FONT
            lc.fill = TOTAL_FILL
            lc.border = CELL_BORDER

            vc = ws.cell(row=total_row, column=label_col + 1, value=value)
            vc.font = TOTAL_FONT
            vc.fill = TOTAL_FILL
            vc.border = CELL_BORDER
            vc.alignment = Alignment(horizontal="right")
            total_row += 1

    # Metadata sheet
    ws_meta = wb.create_sheet("Metadata")
    meta_rows = [
        ("Field", "Value"),
        ("Filename", result.filename),
        ("Provider", result.provider),
        ("Model", result.model),
        ("Confidence Score", f"{result.confidence_score}%"),
        ("Assessment", result.assessment),
        ("Extracted At", result.extracted_at.isoformat()),
        ("Warnings", "; ".join(result.warnings) if result.warnings else "None"),
    ]
    for r_idx, (k, v) in enumerate(meta_rows, start=1):
        kc = ws_meta.cell(row=r_idx, column=1, value=k)
        vc = ws_meta.cell(row=r_idx, column=2, value=str(v))
        kc.font = Font(bold=(r_idx == 1), name="Arial", size=10)
        vc.font = Font(name="Arial", size=10)
        if r_idx == 1:
            kc.fill = HEADER_FILL
            vc.fill = HEADER_FILL

    # Auto-fit columns (approximate)
    for sheet in [ws, ws_meta]:
        for col in sheet.columns:
            max_len = max((len(str(c.value or "")) for c in col), default=10)
            sheet.column_dimensions[col[0].column_letter].width = min(max_len + 4, 60)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
