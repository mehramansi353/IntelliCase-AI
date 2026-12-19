import pytest

from dashboard.dashboard_case_explorer import format_value

from models.enums import CaseStatus


@pytest.mark.parametrize(
    "value, expected",
    [
        (None, "Not available"),
        (True, "Yes"),
        (False, "No"),
        ("Rahul Sharma", "Rahul Sharma"),
        ("0000000001", "0000000001"),
        (CaseStatus.ESCALATED, "Escalated")
    ]
)
def test_format_value(value, expected):

    assert format_value(value) == expected