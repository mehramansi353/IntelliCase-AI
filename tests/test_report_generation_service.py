import csv

from unittest.mock import patch

import pytest

from models.batch_model import DocumentFailure

from models.enums import (
    ProcessingStatus,
    TaskStatus
)

from models.workflow_model import BatchProcessingResult

from services.report_generation_service import (
    ReportGenerationService
)

from utils.exceptions import OutputGenerationError


def read_report(report_file):

    with report_file.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        return list(csv.DictReader(file))


def test_successful_report_generation(
    tmp_path,
    sample_batch_result
):

    service = ReportGenerationService()

    report = service.generate_report(
        sample_batch_result,
        tmp_path
    )

    assert report.exists()
    assert report.name == "final_report.csv"

    rows = read_report(report)

    assert len(rows) == 1

    assert rows[0]["customer_name"] == "Rahul Sharma"
    assert rows[0]["phone_number"] == "0000000001"
    assert rows[0]["case_status"] == "Escalated"
    assert rows[0]["processing_status"] == "Completed"

    assert rows[0]["extraction_status"] == "Success"
    assert rows[0]["email_status"] == "Success"
    assert rows[0]["summary_status"] == "Success"


def test_ingestion_failure_included_in_report(
    tmp_path,
    sample_batch_result
):

    sample_batch_result.ingestion_failures.append(
        DocumentFailure(
            file_name="invalid.pdf",
            error_type="DocumentReadError",
            error_message="Unable to read document."
        )
    )

    service = ReportGenerationService()

    report = service.generate_report(
        sample_batch_result,
        tmp_path
    )

    rows = read_report(report)

    assert len(rows) == 2

    failure = next(
        row for row in rows
        if row["file_name"] == "invalid.pdf"
    )

    assert failure["processing_status"] == "Failed"
    assert failure["extraction_status"] == "Skipped"
    assert failure["email_status"] == "Skipped"
    assert failure["summary_status"] == "Skipped"

    assert "DocumentReadError" in failure["error_details"]


def test_partial_success_report(
    tmp_path,
    sample_batch_result
):

    case = sample_batch_result.cases[0]

    case.processing_status = (
        ProcessingStatus.PARTIAL_SUCCESS
    )

    case.customer_email = None

    case.task_results[1].status = TaskStatus.FAILED

    case.task_results[1].error_message = (
        "Email generation failed."
    )

    service = ReportGenerationService()

    report = service.generate_report(
        sample_batch_result,
        tmp_path
    )

    row = read_report(report)[0]

    assert row["processing_status"] == "Partial Success"
    assert row["email_status"] == "Failed"
    assert row["email_generated"] == "False"
    assert row["summary_generated"] == "True"

    assert "Email generation failed." in row["error_details"]


def test_empty_batch_report(tmp_path):

    batch = BatchProcessingResult(
        provider="openai",
        execution_mode="Sequential"
    )

    service = ReportGenerationService()

    report = service.generate_report(
        batch,
        tmp_path
    )

    assert report.exists()

    assert read_report(report) == []

    with report.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        headers = next(csv.reader(file))

    assert headers == service.REPORT_COLUMNS


def test_csv_formula_injection_protection(
    tmp_path,
    sample_batch_result
):

    sample_batch_result.cases[0].complaint_data.customer_name = (
        "=1+1"
    )

    service = ReportGenerationService()

    report = service.generate_report(
        sample_batch_result,
        tmp_path
    )

    row = read_report(report)[0]

    assert row["customer_name"] == "'=1+1"


def test_missing_customer_information(
    tmp_path,
    sample_batch_result
):

    complaint = sample_batch_result.cases[0].complaint_data

    complaint.customer_name = None
    complaint.email = None
    complaint.phone_number = None

    service = ReportGenerationService()

    report = service.generate_report(
        sample_batch_result,
        tmp_path
    )

    row = read_report(report)[0]

    assert row["customer_name"] == ""
    assert row["email"] == ""
    assert row["phone_number"] == ""


def test_report_generation_failure(
    tmp_path,
    sample_batch_result
):

    service = ReportGenerationService()

    with patch(
        "services.report_generation_service.csv.DictWriter",
        side_effect=OSError("CSV writing failed")
    ):

        with pytest.raises(OutputGenerationError):

            service.generate_report(
                sample_batch_result,
                tmp_path
            )

    assert not (
        tmp_path / "final_report.csv.tmp"
    ).exists()