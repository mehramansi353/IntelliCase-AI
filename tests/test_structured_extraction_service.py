from pathlib import Path
from unittest.mock import patch

import pytest

from langchain_core.runnables import RunnableLambda

from models.complaint_model import ComplaintData
from models.document_model import DocumentData

from services.structured_extraction_service import (
    StructuredExtractionService
)

from utils.exceptions import StructuredExtractionError


@pytest.fixture
def sample_document():

    return DocumentData(
        file_name="complaint_001.txt",
        file_path=Path("data/complaint_001.txt"),
        file_type="txt",
        content="Customer reported internet connectivity issues.",
        file_size=100
    )


@pytest.fixture
def sample_complaint():

    return ComplaintData(
        customer_name="Rahul Sharma",
        email="rahul@example.com",
        phone_number="0000000001",
        product_service="Broadband Internet Service",
        complaint_category="Connectivity",
        issue_description="Internet connectivity issues.",
        resolution_provided="Router restarted.",
        is_complaint=True,
        escalation_required=True,
        supporting_document_available=False,
        case_status="Escalated"
    )


@patch(
    "services.structured_extraction_service.LLMFactory.create_llm"
)
def test_successful_extraction(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    mock_llm = mock_create_llm.return_value

    mock_llm.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_complaint)
    )

    service = StructuredExtractionService("openai")

    result = service.extract(sample_document)

    assert isinstance(result, ComplaintData)
    assert result.customer_name == "Rahul Sharma"

    mock_create_llm.assert_called_once_with("openai")

    mock_llm.with_structured_output.assert_called_once_with(
        ComplaintData
    )


@patch(
    "services.structured_extraction_service.LLMFactory.create_llm"
)
def test_initialization_failure(mock_create_llm):

    mock_create_llm.side_effect = ValueError(
        "Invalid provider"
    )

    with pytest.raises(StructuredExtractionError):
        StructuredExtractionService("invalid")


@patch(
    "services.structured_extraction_service.LLMFactory.create_llm"
)
def test_llm_invocation_failure(
    mock_create_llm,
    sample_document
):

    def failing_runnable(_):
        raise RuntimeError("LLM invocation failed")

    mock_llm = mock_create_llm.return_value

    mock_llm.with_structured_output.return_value = (
        RunnableLambda(failing_runnable)
    )

    service = StructuredExtractionService("openai")

    with pytest.raises(StructuredExtractionError):
        service.extract(sample_document)


@patch(
    "services.structured_extraction_service.LLMFactory.create_llm"
)
def test_unexpected_response_type(
    mock_create_llm,
    sample_document
):

    mock_llm = mock_create_llm.return_value

    mock_llm.with_structured_output.return_value = (
        RunnableLambda(lambda _: "Unexpected response")
    )

    service = StructuredExtractionService("openai")

    with pytest.raises(StructuredExtractionError):
        service.extract(sample_document)


@patch(
    "services.structured_extraction_service.LLMFactory.create_llm"
)
def test_gemini_provider_selection(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    mock_llm = mock_create_llm.return_value

    mock_llm.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_complaint)
    )

    service = StructuredExtractionService("gemini")

    result = service.extract(sample_document)

    assert isinstance(result, ComplaintData)

    mock_create_llm.assert_called_once_with("gemini")