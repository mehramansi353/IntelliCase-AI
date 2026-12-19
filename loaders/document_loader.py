
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from models.document_model import DocumentData
from utils.logger import get_logger
from utils.exceptions import (
    UnsupportedFileTypeError,
    DocumentReadError,
    EmptyDocumentError
)


logger = get_logger(__name__)


class DocumentLoader:

    SUPPORTED_EXTENSIONS = {
        ".pdf",
        ".docx",
        ".txt"
    }

    @staticmethod
    def _read_txt(file_path: Path) -> str:
        """Extract text from a TXT document."""

        return file_path.read_text(
            encoding="utf-8-sig"
        )

    @staticmethod
    def _read_pdf(file_path: Path) -> str:
        """Extract text from all PDF pages."""

        reader = PdfReader(str(file_path))

        pages = []

        for page in reader.pages:
            page_text = page.extract_text() or ""
            pages.append(page_text)

        return "\n".join(pages)

    @staticmethod
    def _read_docx(file_path: Path) -> str:
        """Extract text from a Word document."""

        document = Document(str(file_path))

        text_parts = []

        # Extract paragraphs
        for paragraph in document.paragraphs:
            if paragraph.text.strip():
                text_parts.append(paragraph.text)

        # Extract table content
        for table in document.tables:
            for row in table.rows:

                row_text = " | ".join(
                    cell.text for cell in row.cells
                )

                if row_text.strip():
                    text_parts.append(row_text)

        return "\n".join(text_parts)

    @classmethod
    def load_document(
        cls,
        file_path: str | Path
    ) -> DocumentData:
        """Load and validate a supported document."""

        file_path = Path(file_path)

        logger.info(
            "Loading document: %s",
            file_path.name
        )

        if not file_path.is_file():
            raise DocumentReadError(
                f"File not found or invalid: "
                f"{file_path.name}"
            )

        extension = file_path.suffix.lower()

        if extension not in cls.SUPPORTED_EXTENSIONS:
            raise UnsupportedFileTypeError(
                f"Unsupported file type: {extension}"
            )

        readers = {
            ".txt": cls._read_txt,
            ".pdf": cls._read_pdf,
            ".docx": cls._read_docx
        }

        try:

            reader = readers[extension]

            content = reader(file_path).strip()

            file_size = file_path.stat().st_size

        except Exception as error:

            raise DocumentReadError(
                f"Unable to read document: "
                f"{file_path.name}"
            ) from error

        if not content:
            raise EmptyDocumentError(
                f"No readable text found in: "
                f"{file_path.name}"
            )

        document_data = DocumentData(
            file_name=file_path.name,
            file_path=file_path.resolve(),
            file_type=extension.lstrip("."),
            content=content,
            file_size=file_size
        )

        logger.info(
            "Document loaded successfully: %s | Words: %d",
            document_data.file_name,
            document_data.word_count
        )

        return document_data
