from pathlib import Path
from unittest.mock import patch

import pytest

from langchain_core.runnables import RunnableLambda

from models.document_model import DocumentData
from models.complaint_model import ComplaintData
from models.email_model import CustomerEmailData

from services.customer_email_service import (
    CustomerEmailService
)

from utils.exceptions import EmailGenerationError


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
def sample_email():

    return CustomerEmailData(
        subject="Update on Your Connectivity Complaint",
        body=(
            "Dear Rahul Sharma,\n\n"
            "Your complaint has been escalated.\n\n"
            "Regards,\nCustomer Support Team"
        )
    )


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_successful_email_generation(
    mock_create_llm,
    sample_document,
    sample_complaint,
    sample_email
):

    mock_llm = mock_create_llm.return_value

    mock_llm.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_email)
    )

    service = CustomerEmailService("openai")

    result = service.generate_email(
        sample_document,
        sample_complaint
    )

    assert isinstance(result, CustomerEmailData)
    assert result.subject == sample_email.subject
    assert result.body == sample_email.body

    mock_llm.with_structured_output.assert_called_once_with(
        CustomerEmailData
    )


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_initialization_failure(mock_create_llm):

    mock_create_llm.side_effect = ValueError(
        "Invalid provider"
    )

    with pytest.raises(EmailGenerationError):

        CustomerEmailService("invalid")


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_email_generation_failure(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    def failing_runnable(_):

        raise RuntimeError("LLM invocation failed")

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(failing_runnable)
    )

    service = CustomerEmailService("openai")

    with pytest.raises(EmailGenerationError):

        service.generate_email(
            sample_document,
            sample_complaint
        )


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_unexpected_response_type(
    mock_create_llm,
    sample_document,
    sample_complaint
):

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: "Invalid response")
    )

    service = CustomerEmailService("openai")

    with pytest.raises(EmailGenerationError):

        service.generate_email(
            sample_document,
            sample_complaint
        )


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_skip_non_complaint(
    mock_create_llm,
    sample_document,
    sample_complaint,
    sample_email
):

    sample_complaint.is_complaint = False

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_email)
    )

    service = CustomerEmailService("openai")

    with patch.object(service, "chain") as mock_chain:

        result = service.generate_email(
            sample_document,
            sample_complaint
        )

        assert result is None

        mock_chain.invoke.assert_not_called()


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_missing_contact_information(
    mock_create_llm,
    sample_document,
    sample_complaint,
    sample_email
):

    sample_complaint.email = None
    sample_complaint.phone_number = None

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_email)
    )

    service = CustomerEmailService("openai")

    result = service.generate_email(
        sample_document,
        sample_complaint
    )

    assert isinstance(result, CustomerEmailData)


@patch(
    "services.customer_email_service.LLMFactory.create_llm"
)
def test_gemini_provider_selection(
    mock_create_llm,
    sample_document,
    sample_complaint,
    sample_email
):

    mock_create_llm.return_value.with_structured_output.return_value = (
        RunnableLambda(lambda _: sample_email)
    )

    service = CustomerEmailService("gemini")

    result = service.generate_email(
        sample_document,
        sample_complaint
    )

    assert isinstance(result, CustomerEmailData)

    mock_create_llm.assert_called_once_with("gemini")