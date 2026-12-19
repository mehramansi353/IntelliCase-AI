import pytest

from pydantic import ValidationError

from models.complaint_model import ComplaintData
from models.enums import ComplaintCategory, CaseStatus


@pytest.fixture
def valid_complaint_data():

    return {
        "customer_name": "Rahul Sharma",
        "email": "rahul@example.com",
        "phone_number": "0000000001",
        "product_service": "Broadband Internet Service",
        "complaint_category": "Connectivity",
        "issue_description": "Frequent internet disconnections.",
        "resolution_provided": "Router restarted.",
        "is_complaint": True,
        "escalation_required": True,
        "supporting_document_available": False,
        "case_status": "Escalated"
    }


def test_valid_complaint_model(valid_complaint_data):

    complaint = ComplaintData(**valid_complaint_data)

    assert complaint.customer_name == "Rahul Sharma"
    assert complaint.is_complaint is True
    assert complaint.complaint_category == ComplaintCategory.CONNECTIVITY
    assert complaint.case_status == CaseStatus.ESCALATED


def test_missing_contact_information(valid_complaint_data):

    valid_complaint_data["email"] = None
    valid_complaint_data["phone_number"] = None

    complaint = ComplaintData(**valid_complaint_data)

    assert complaint.email is None
    assert complaint.phone_number is None


def test_invalid_email(valid_complaint_data):

    valid_complaint_data["email"] = "invalid-email"

    with pytest.raises(ValidationError):
        ComplaintData(**valid_complaint_data)


def test_invalid_complaint_category(valid_complaint_data):

    valid_complaint_data["complaint_category"] = "Invalid Category"

    with pytest.raises(ValidationError):
        ComplaintData(**valid_complaint_data)


def test_invalid_case_status(valid_complaint_data):

    valid_complaint_data["case_status"] = "Invalid Status"

    with pytest.raises(ValidationError):
        ComplaintData(**valid_complaint_data)


def test_missing_required_field(valid_complaint_data):

    del valid_complaint_data["customer_name"]

    with pytest.raises(ValidationError):
        ComplaintData(**valid_complaint_data)


def test_unexpected_field(valid_complaint_data):

    valid_complaint_data["compensation_amount"] = 5000

    with pytest.raises(ValidationError):
        ComplaintData(**valid_complaint_data)


def test_phone_number_preserves_leading_zeros(valid_complaint_data):

    complaint = ComplaintData(**valid_complaint_data)

    assert complaint.phone_number == "0000000001"


def test_unknown_business_information(valid_complaint_data):

    valid_complaint_data["escalation_required"] = None
    valid_complaint_data["supporting_document_available"] = None
    valid_complaint_data["case_status"] = "Unknown"

    complaint = ComplaintData(**valid_complaint_data)

    assert complaint.escalation_required is None
    assert complaint.supporting_document_available is None
    assert complaint.case_status == CaseStatus.UNKNOWN


def test_string_whitespace_removed(valid_complaint_data):

    valid_complaint_data["customer_name"] = "  Rahul Sharma  "

    complaint = ComplaintData(**valid_complaint_data)

    assert complaint.customer_name == "Rahul Sharma"


def test_json_serialization(valid_complaint_data):

    complaint = ComplaintData(**valid_complaint_data)

    result = complaint.model_dump(mode="json")

    assert result["complaint_category"] == "Connectivity"
    assert result["case_status"] == "Escalated"
    assert result["is_complaint"] is True