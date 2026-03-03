"""
core/extractor.py
Converts uploaded file bytes into plain text for the LLM agent.
Supports: PDF (.pdf), Excel (.xlsx, .xls), Word (.docx, .doc)
"""
from __future__ import annotations

import io


ALLOWED_EXTENSIONS = {"pdf", "xlsx", "xls", "docx", "doc"}


def get_extension(filename: str) -> str:
    return filename.lower().rsplit(".", 1)[-1]


def extract_text(file_bytes: bytes, filename: str) -> tuple[str, int | None]:
    """
    Extract raw text from a file.
    Returns (text, page_count). page_count is None for non-PDF files.
    """
    ext = get_extension(filename)

    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported format: .{ext}. Accepted: PDF, Excel, Word.")

    if ext == "pdf":
        return _from_pdf(file_bytes)
    elif ext in ("xlsx", "xls"):
        return _from_excel(file_bytes, ext), None
    elif ext in ("docx", "doc"):
        return _from_word(file_bytes), None

    raise ValueError(f"Unsupported format: .{ext}")


# ── PDF ───────────────────────────────────────────────────────────────────────

def _from_pdf(file_bytes: bytes) -> tuple[str, int]:
    import fitz  # PyMuPDF

    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = []
    for i, page in enumerate(doc):
        text = page.get_text()
        if text.strip():
            pages.append(f"[Page {i + 1}]\n{text}")
    return "\n\n".join(pages).strip(), len(doc)


# ── Excel ─────────────────────────────────────────────────────────────────────

def _from_excel(file_bytes: bytes, ext: str) -> str:
    if ext == "xlsx":
        return _excel_openpyxl(file_bytes)

    # .xls — try xlrd first, fallback to openpyxl
    try:
        return _excel_xlrd(file_bytes)
    except Exception:
        return _excel_openpyxl(file_bytes)


def _excel_openpyxl(file_bytes: bytes) -> str:
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(file_bytes), data_only=True)
    parts = []
    for sheet in wb.worksheets:
        rows = []
        for row in sheet.iter_rows(values_only=True):
            cells = [str(c) if c is not None else "" for c in row]
            if any(c.strip() for c in cells):
                rows.append(" | ".join(cells))
        if rows:
            parts.append(f"[Sheet: {sheet.title}]\n" + "\n".join(rows))
    return "\n\n".join(parts).strip()


def _excel_xlrd(file_bytes: bytes) -> str:
    import xlrd

    wb = xlrd.open_workbook(file_contents=file_bytes)
    parts = []
    for sheet in wb.sheets():
        rows = []
        for row_idx in range(sheet.nrows):
            cells = [str(sheet.cell_value(row_idx, col)) for col in range(sheet.ncols)]
            if any(c.strip() for c in cells):
                rows.append(" | ".join(cells))
        if rows:
            parts.append(f"[Sheet: {sheet.name}]\n" + "\n".join(rows))
    return "\n\n".join(parts).strip()


# ── Word ──────────────────────────────────────────────────────────────────────

def _from_word(file_bytes: bytes) -> str:
    import docx

    doc = docx.Document(io.BytesIO(file_bytes))
    parts = []

    for para in doc.paragraphs:
        if para.text.strip():
            parts.append(para.text)

    for table in doc.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells]
            if any(cells):
                parts.append(" | ".join(cells))

    return "\n".join(parts).strip()
