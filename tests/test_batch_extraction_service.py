from pathlib import Path
from unittest.mock import patch

import pytest

from models.document_model import DocumentData
from models.complaint_model import ComplaintData

from models.extraction_model import (
    ExtractionBatchResult
)

from services.batch_extraction_service import (
    BatchExtractionService
)

from utils.exceptions import StructuredExtractionError


@pytest.fixture
def sample_documents():

    return [
        DocumentData(
            file_name=f"complaint_{index:03d}.txt",
            file_path=Path(
                f"data/complaint_{index:03d}.txt"
            ),
            file_type="txt",
            content="Sample customer complaint.",
            file_size=100
        )
        for index in range(1, 4)
    ]


@pytest.fixture
def sample_complaint():

    return ComplaintData(
        customer_name="Test Customer",
        email="test@example.com",
        phone_number="0000000001",
        product_service="Test Service",
        complaint_category="Connectivity",
        issue_description="Connectivity issue.",
        resolution_provided="Investigation initiated.",
        is_complaint=True,
        escalation_required=False,
        supporting_document_available=False,
        case_status="Open"
    )


@patch(
    "services.batch_extraction_service.StructuredExtractionService"
)
def test_successful_batch_extraction(
    mock_service,
    sample_documents,
    sample_complaint
):

    mock_service.return_value.extract.return_value = (
        sample_complaint
    )

    service = BatchExtractionService("openai")

    result = service.extract_documents(sample_documents)

    assert result.total_count == 3
    assert result.successful_count == 3
    assert result.failed_count == 0
    assert result.success_rate == 100.0

    assert mock_service.return_value.extract.call_count == 3


@patch(
    "services.batch_extraction_service.StructuredExtractionService"
)
def test_partial_batch_failure(
    mock_service,
    sample_documents,
    sample_complaint
):

    mock_service.return_value.extract.side_effect = [
        sample_complaint,
        StructuredExtractionError("Extraction failed"),
        sample_complaint
    ]

    service = BatchExtractionService("openai")

    result = service.extract_documents(sample_documents)

    assert result.total_count == 3
    assert result.successful_count == 2
    assert result.failed_count == 1
    assert result.success_rate == 66.67

    assert result.failures[0].file_name == "complaint_002.txt"

    assert result.failures[0].error_type == (
        "StructuredExtractionError"
    )


@patch(
    "services.batch_extraction_service.StructuredExtractionService"
)
def test_all_documents_fail(
    mock_service,
    sample_documents
):

    mock_service.return_value.extract.side_effect = (
        StructuredExtractionError("Extraction failed")
    )

    service = BatchExtractionService("openai")

    result = service.extract_documents(sample_documents)

    assert result.total_count == 3
    assert result.successful_count == 0
    assert result.failed_count == 3
    assert result.success_rate == 0.0


@patch(
    "services.batch_extraction_service.StructuredExtractionService"
)
def test_empty_document_batch(mock_service):

    service = BatchExtractionService("openai")

    result = service.extract_documents([])

    assert result.total_count == 0
    assert result.successful_count == 0
    assert result.failed_count == 0
    assert result.success_rate == 0.0

    mock_service.return_value.extract.assert_not_called()


@patch(
    "services.batch_extraction_service.StructuredExtractionService"
)
def test_processing_time_recorded(
    mock_service,
    sample_documents,
    sample_complaint
):

    mock_service.return_value.extract.return_value = (
        sample_complaint
    )

    service = BatchExtractionService("openai")

    result = service.extract_documents(sample_documents)

    for extraction in result.results:

        assert extraction.processing_time_seconds >= 0


def test_default_batch_result():

    result = ExtractionBatchResult()

    assert result.results == []
    assert result.failures == []
    assert result.total_count == 0
    assert result.success_rate == 0.0


def test_batch_result_list_isolation():

    first = ExtractionBatchResult()
    second = ExtractionBatchResult()

    assert first.results is not second.results
    assert first.failures is not second.failures