from pathlib import Path
from unittest.mock import patch

import pytest

from langchain_core.runnables import RunnableLambda

from models.document_model import DocumentData
from models.complaint_model import ComplaintData
from models.summary_model import CaseSummaryData
from models.enums import CaseStatus, ComplaintCategory

from services.case_summary_service import CaseSummaryService

from utils.exceptions import SummaryGenerationError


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


@pytest.fixture
def sample_summary():

    return CaseSummaryData(
        case_overview="Customer reported connectivity issues.",
        key_issue="Frequent internet disconnections.",
        actions_taken="Router restarted remotely.",
        current_status="Escalated",
        recommended_next_action="Investigate network connectivity."
    )


@patch("services.case_summary_service.LLMFactory.create_llm")
def test_successful_summary_generation(
    mock_create_llm,
    sample_document,
    sample_complaint,
    sample_summary
):

    mock_llm = mock_create_llm.return_value

    mock_llm.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_summary)
    )

    service = CaseSummaryService("openai")

    result = service.generate_summary(
        sample_document,
        sample_complaint
    )

    assert isinstance(result, CaseSummaryData)

    assert result.current_status == CaseStatus.ESCALATED

    mock_llm.with_structured_output.assert_called_once_with(
        CaseSummaryData
    )


@patch("services.case_summary_service.LLMFactory.create_llm")
def test_initialization_failure(mock_create_llm):

    mock_create_llm.side_effect = ValueError(
        "Invalid provider"
    )

    with pytest.raises(SummaryGenerationError):

        CaseSummaryService("invalid")


@patch("services.case_summary_service.LLMFactory.create_llm")
def test_summary_generation_failure(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    def failing_runnable(_):

        raise RuntimeError("LLM invocation failed")

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(failing_runnable)
    )

    service = CaseSummaryService("openai")

    with pytest.raises(SummaryGenerationError):

        service.generate_summary(
            sample_document,
            sample_complaint
        )


@patch("services.case_summary_service.LLMFactory.create_llm")
def test_unexpected_response_type(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: "Invalid response")
    )

    service = CaseSummaryService("openai")

    with pytest.raises(SummaryGenerationError):

        service.generate_summary(
            sample_document,
            sample_complaint
        )


@patch("services.case_summary_service.LLMFactory.create_llm")
def test_general_inquiry_summary(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    sample_complaint.is_complaint = False

    sample_complaint.complaint_category = (
        ComplaintCategory.GENERAL_INQUIRY
    )

    sample_complaint.case_status = CaseStatus.CLOSED

    inquiry_summary = CaseSummaryData(
        case_overview="Customer requested membership information.",
        key_issue="Membership benefits inquiry.",
        actions_taken="Membership details provided.",
        current_status="Closed",
        recommended_next_action="No further action required."
    )

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: inquiry_summary)
    )

    service = CaseSummaryService("openai")

    result = service.generate_summary(
        sample_document,
        sample_complaint
    )

    assert isinstance(result, CaseSummaryData)

    assert result.current_status == CaseStatus.CLOSED


@patch("services.case_summary_service.LLMFactory.create_llm")
def test_gemini_provider_selection(
    mock_create_llm,
    sample_document,
    sample_complaint,
    sample_summary
):

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_summary)
    )

    service = CaseSummaryService("gemini")

    result = service.generate_summary(
        sample_document,
        sample_complaint
    )

    assert isinstance(result, CaseSummaryData)

    mock_create_llm.assert_called_once_with("gemini")


@patch("services.case_summary_service.logger")
@patch("services.case_summary_service.LLMFactory.create_llm")
def test_status_mismatch_warning(
    mock_create_llm,
    mock_logger,
    sample_document,
    sample_complaint,
    sample_summary
):

    sample_summary.current_status = CaseStatus.IN_PROGRESS

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_summary)
    )

    service = CaseSummaryService("openai")

    result = service.generate_summary(
        sample_document,
        sample_complaint
    )

    assert result.current_status == CaseStatus.IN_PROGRESS

    assert sample_complaint.case_status == CaseStatus.ESCALATED

    mock_logger.warning.assert_called_once()

    assert "Case status mismatch" in (
        mock_logger.warning.call_args.args[0]
    )


@patch("services.case_summary_service.logger")
@patch("services.case_summary_service.LLMFactory.create_llm")
def test_matching_status_no_warning(
    mock_create_llm,
    mock_logger,
    sample_document,
    sample_complaint,
    sample_summary
):

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_summary)
    )

    service = CaseSummaryService("openai")

    result = service.generate_summary(
        sample_document,
        sample_complaint
    )

    assert result.current_status == sample_complaint.case_status

    mock_logger.warning.assert_not_called()