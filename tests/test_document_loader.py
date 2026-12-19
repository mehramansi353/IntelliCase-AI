
import pytest

from docx import Document
from reportlab.pdfgen import canvas

from loaders.document_loader import DocumentLoader

from utils.exceptions import (
    DocumentReadError,
    EmptyDocumentError,
    UnsupportedFileTypeError
)


def test_load_txt(tmp_path):

    file_path = tmp_path / "sample.txt"

    file_path.write_text(
        "Customer complaint details",
        encoding="utf-8"
    )

    result = DocumentLoader.load_document(file_path)

    assert result.file_name == "sample.txt"
    assert result.file_type == "txt"
    assert result.content == "Customer complaint details"
    assert result.word_count == 3
    assert result.file_size > 0


def test_load_pdf(tmp_path):

    file_path = tmp_path / "sample.pdf"

    pdf = canvas.Canvas(str(file_path))

    pdf.drawString(
        100, 750, "Customer complaint details"
    )

    pdf.save()

    result = DocumentLoader.load_document(file_path)

    assert result.file_type == "pdf"
    assert "Customer complaint details" in result.content


def test_load_docx(tmp_path):

    file_path = tmp_path / "sample.docx"

    document = Document()

    document.add_paragraph(
        "Customer complaint details"
    )

    document.save(str(file_path))

    result = DocumentLoader.load_document(file_path)

    assert result.file_type == "docx"
    assert "Customer complaint details" in result.content


def test_load_docx_table(tmp_path):

    file_path = tmp_path / "table.docx"

    document = Document()

    table = document.add_table(rows=1, cols=2)

    table.cell(0, 0).text = "Customer Name"
    table.cell(0, 1).text = "Sample Customer"

    document.save(str(file_path))

    result = DocumentLoader.load_document(file_path)

    assert "Customer Name" in result.content
    assert "Sample Customer" in result.content


def test_empty_document(tmp_path):

    file_path = tmp_path / "empty.txt"

    file_path.write_text("", encoding="utf-8")

    with pytest.raises(EmptyDocumentError):
        DocumentLoader.load_document(file_path)


def test_whitespace_document(tmp_path):

    file_path = tmp_path / "whitespace.txt"

    file_path.write_text("   \n  ", encoding="utf-8")

    with pytest.raises(EmptyDocumentError):
        DocumentLoader.load_document(file_path)


def test_unsupported_file_type(tmp_path):

    file_path = tmp_path / "sample.csv"

    file_path.write_text(
        "sample,data",
        encoding="utf-8"
    )

    with pytest.raises(UnsupportedFileTypeError):
        DocumentLoader.load_document(file_path)


def test_corrupted_pdf(tmp_path):

    file_path = tmp_path / "corrupted.pdf"

    file_path.write_text(
        "Invalid PDF content",
        encoding="utf-8"
    )

    with pytest.raises(DocumentReadError):
        DocumentLoader.load_document(file_path)


def test_missing_file(tmp_path):

    file_path = tmp_path / "missing.txt"

    with pytest.raises(DocumentReadError):
        DocumentLoader.load_document(file_path)


def test_uppercase_extension(tmp_path):

    file_path = tmp_path / "sample.TXT"

    file_path.write_text(
        "Sample complaint",
        encoding="utf-8"
    )

    result = DocumentLoader.load_document(file_path)

    assert result.file_type == "txt"


def test_utf8_bom_file(tmp_path):

    file_path = tmp_path / "sample.txt"

    file_path.write_text(
        "Customer complaint",
        encoding="utf-8-sig"
    )

    result = DocumentLoader.load_document(file_path)

    assert result.content == "Customer complaint"
