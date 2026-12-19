
import pytest

from services.document_ingestion_service import (
    DocumentIngestionService
)

from models.batch_model import BatchResult

from utils.exceptions import DocumentReadError


def test_successful_batch(tmp_path):

    for index in range(3):

        file_path = tmp_path / f"complaint_{index}.txt"

        file_path.write_text(
            f"Customer complaint number {index}",
            encoding="utf-8"
        )

    result = DocumentIngestionService.load_documents(
        tmp_path
    )

    assert result.total_count == 3
    assert result.successful_count == 3
    assert result.failed_count == 0
    assert result.success_rate == 100.0


def test_batch_with_invalid_documents(tmp_path):

    (tmp_path / "valid.txt").write_text(
        "Valid complaint",
        encoding="utf-8"
    )

    (tmp_path / "empty.txt").write_text(
        "",
        encoding="utf-8"
    )

    (tmp_path / "unsupported.csv").write_text(
        "sample,data",
        encoding="utf-8"
    )

    (tmp_path / "corrupted.pdf").write_text(
        "Invalid PDF",
        encoding="utf-8"
    )

    result = DocumentIngestionService.load_documents(
        tmp_path
    )

    assert result.total_count == 4
    assert result.successful_count == 1
    assert result.failed_count == 3
    assert result.success_rate == 25.0

    error_types = {
        failure.error_type
        for failure in result.failures
    }

    assert error_types == {
        "EmptyDocumentError",
        "UnsupportedFileTypeError",
        "DocumentReadError"
    }


def test_empty_directory(tmp_path):

    result = DocumentIngestionService.load_documents(
        tmp_path
    )

    assert result.total_count == 0
    assert result.successful_count == 0
    assert result.failed_count == 0
    assert result.success_rate == 0.0


def test_invalid_directory(tmp_path):

    invalid_path = tmp_path / "missing_directory"

    with pytest.raises(DocumentReadError):

        DocumentIngestionService.load_documents(
            invalid_path
        )


def test_ignore_subdirectories(tmp_path):

    (tmp_path / "subfolder").mkdir()

    (tmp_path / "valid.txt").write_text(
        "Customer complaint",
        encoding="utf-8"
    )

    result = DocumentIngestionService.load_documents(
        tmp_path
    )

    assert result.total_count == 1
    assert result.successful_count == 1


def test_default_batch_result():

    result = BatchResult()

    assert result.documents == []
    assert result.failures == []
    assert result.total_count == 0
    assert result.success_rate == 0.0


def test_batch_result_list_isolation():

    first_result = BatchResult()
    second_result = BatchResult()

    assert first_result.documents is not second_result.documents

    assert first_result.failures is not second_result.failures
