import json

from unittest.mock import patch

import pytest

from models.enums import ProcessingStatus

from services.output_generation_service import (
    OutputGenerationService
)

from utils.exceptions import OutputGenerationError


def test_successful_output_generation(
    tmp_path,
    sample_batch_result
):

    service = OutputGenerationService(tmp_path)

    result = service.generate_outputs(
        sample_batch_result
    )

    assert result.structured_data_count == 1
    assert result.customer_email_count == 1
    assert result.case_summary_count == 1
    assert result.total_files_generated == 4

    assert result.report_file.exists()

    assert (
        tmp_path / "structured_data"
        / "complaint_001.json"
    ).exists()

    assert (
        tmp_path / "customer_emails"
        / "complaint_001.txt"
    ).exists()

    assert (
        tmp_path / "case_summaries"
        / "complaint_001.txt"
    ).exists()


def test_structured_json_content(
    tmp_path,
    sample_batch_result
):

    service = OutputGenerationService(tmp_path)

    result = service.generate_outputs(
        sample_batch_result
    )

    content = json.loads(
        result.structured_data_files[0].read_text(
            encoding="utf-8"
        )
    )

    assert content["customer_name"] == "Rahul Sharma"
    assert content["phone_number"] == "0000000001"
    assert content["case_status"] == "Escalated"
    assert content["is_complaint"] is True


def test_email_and_summary_content(
    tmp_path,
    sample_batch_result
):

    service = OutputGenerationService(tmp_path)

    result = service.generate_outputs(
        sample_batch_result
    )

    email = result.customer_email_files[0].read_text(
        encoding="utf-8"
    )

    summary = result.case_summary_files[0].read_text(
        encoding="utf-8"
    )

    assert "Subject:" in email
    assert "Dear Rahul" in email

    assert "MANAGEMENT CASE SUMMARY" in summary
    assert "Recommended Next Action:" in summary


def test_non_complaint_skips_email_output(
    tmp_path,
    sample_batch_result
):

    case = sample_batch_result.cases[0]

    case.complaint_data.is_complaint = False
    case.customer_email = None

    service = OutputGenerationService(tmp_path)

    result = service.generate_outputs(
        sample_batch_result
    )

    assert result.structured_data_count == 1
    assert result.customer_email_count == 0
    assert result.case_summary_count == 1
    assert result.total_files_generated == 3


def test_partial_success_preserves_outputs(
    tmp_path,
    sample_batch_result
):

    case = sample_batch_result.cases[0]

    case.processing_status = (
        ProcessingStatus.PARTIAL_SUCCESS
    )

    case.customer_email = None

    service = OutputGenerationService(tmp_path)

    result = service.generate_outputs(
        sample_batch_result
    )

    assert result.structured_data_count == 1
    assert result.customer_email_count == 0
    assert result.case_summary_count == 1
    assert result.report_file.exists()


def test_duplicate_filename_handling(
    tmp_path,
    sample_batch_result
):

    duplicate = sample_batch_result.cases[0].model_copy(
        deep=True
    )

    duplicate.file_name = "complaint_001.pdf"
    duplicate.file_type = "pdf"

    sample_batch_result.cases.append(duplicate)

    service = OutputGenerationService(tmp_path)

    result = service.generate_outputs(
        sample_batch_result
    )

    file_names = {
        path.name
        for path in result.structured_data_files
    }

    assert result.structured_data_count == 2

    assert file_names == {
        "complaint_001_txt.json",
        "complaint_001_pdf.json"
    }


def test_previous_outputs_are_cleaned(
    tmp_path,
    sample_batch_result
):

    directory = tmp_path / "structured_data"

    directory.mkdir()

    old_file = directory / "old_complaint.json"

    old_file.write_text(
        "{}",
        encoding="utf-8"
    )

    service = OutputGenerationService(tmp_path)

    service.generate_outputs(sample_batch_result)

    assert not old_file.exists()

    assert (
        directory / "complaint_001.json"
    ).exists()


def test_output_generation_failure(
    tmp_path,
    sample_batch_result
):

    service = OutputGenerationService(tmp_path)

    with patch.object(
        service,
        "_write_text",
        side_effect=OSError("Unable to write file")
    ):

        with pytest.raises(OutputGenerationError):

            service.generate_outputs(
                sample_batch_result
            )