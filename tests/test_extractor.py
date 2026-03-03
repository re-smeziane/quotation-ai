"""Tests for the file extractor."""
import pytest
from app.core.extractor import get_extension, ALLOWED_EXTENSIONS


def test_get_extension_basic():
    assert get_extension("devis.pdf") == "pdf"
    assert get_extension("quote.XLSX") == "xlsx"
    assert get_extension("doc.docx") == "docx"


def test_get_extension_with_dots_in_name():
    assert get_extension("my.quote.v2.pdf") == "pdf"


def test_allowed_extensions():
    assert "pdf" in ALLOWED_EXTENSIONS
    assert "xlsx" in ALLOWED_EXTENSIONS
    assert "xls" in ALLOWED_EXTENSIONS
    assert "docx" in ALLOWED_EXTENSIONS
    assert "doc" in ALLOWED_EXTENSIONS
    assert "txt" not in ALLOWED_EXTENSIONS


def test_extract_text_invalid_format():
    from app.core.extractor import extract_text
    with pytest.raises(ValueError, match="Unsupported format"):
        extract_text(b"data", "file.txt")
