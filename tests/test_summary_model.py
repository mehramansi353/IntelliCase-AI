import pytest

from pydantic import ValidationError

from models.summary_model import CaseSummaryData
from models.enums import CaseStatus


@pytest.fixture
def valid_summary_data():

    return {
        "case_overview": "Customer reported connectivity issues.",
        "key_issue": "Frequent internet disconnections.",
        "actions_taken": "Router restarted remotely.",
        "current_status": "Escalated",
        "recommended_next_action": "Investigate network connectivity."
    }


def test_valid_summary_model(valid_summary_data):

    summary = CaseSummaryData(**valid_summary_data)

    assert summary.current_status == CaseStatus.ESCALATED

    assert summary.key_issue == (
        "Frequent internet disconnections."
    )


def test_invalid_case_status(valid_summary_data):

    valid_summary_data["current_status"] = "Invalid Status"

    with pytest.raises(ValidationError):

        CaseSummaryData(**valid_summary_data)


def test_empty_case_overview(valid_summary_data):

    valid_summary_data["case_overview"] = ""

    with pytest.raises(ValidationError):

        CaseSummaryData(**valid_summary_data)


def test_empty_recommended_action(valid_summary_data):

    valid_summary_data["recommended_next_action"] = ""

    with pytest.raises(ValidationError):

        CaseSummaryData(**valid_summary_data)


def test_missing_required_field(valid_summary_data):

    del valid_summary_data["actions_taken"]

    with pytest.raises(ValidationError):

        CaseSummaryData(**valid_summary_data)


def test_unexpected_field(valid_summary_data):

    valid_summary_data["ticket_number"] = "ABC123"

    with pytest.raises(ValidationError):

        CaseSummaryData(**valid_summary_data)


def test_whitespace_removal(valid_summary_data):

    valid_summary_data["key_issue"] = "  Connectivity issue.  "

    summary = CaseSummaryData(**valid_summary_data)

    assert summary.key_issue == "Connectivity issue."


def test_summary_text_format(valid_summary_data):

    summary = CaseSummaryData(**valid_summary_data)

    result = summary.to_text()

    assert "MANAGEMENT CASE SUMMARY" in result

    assert "Case Overview:" in result

    assert "Key Issue:" in result

    assert "Actions Taken:" in result

    assert "Current Status:\nEscalated" in result

    assert "Recommended Next Action:" in result

    assert summary.recommended_next_action in result