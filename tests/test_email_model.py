import pytest

from pydantic import ValidationError

from models.email_model import CustomerEmailData


def test_valid_email_model():

    email = CustomerEmailData(
        subject="Complaint Update",
        body="Dear Customer,\n\nYour case is under review."
    )

    assert email.subject == "Complaint Update"
    assert "Dear Customer" in email.body


def test_empty_subject():

    with pytest.raises(ValidationError):

        CustomerEmailData(
            subject="",
            body="Sample email body."
        )


def test_empty_body():

    with pytest.raises(ValidationError):

        CustomerEmailData(
            subject="Complaint Update",
            body=""
        )


def test_whitespace_removal():

    email = CustomerEmailData(
        subject="  Complaint Update  ",
        body="  Sample email body.  "
    )

    assert email.subject == "Complaint Update"
    assert email.body == "Sample email body."


def test_unexpected_field():

    with pytest.raises(ValidationError):

        CustomerEmailData(
            subject="Complaint Update",
            body="Sample email body.",
            recipient="customer@example.com"
        )


def test_email_text_format():

    email = CustomerEmailData(
        subject="Complaint Update",
        body="Dear Customer,\n\nThank you."
    )

    expected = (
        "Subject: Complaint Update\n\n"
        "Dear Customer,\n\nThank you."
    )

    assert email.to_text() == expected