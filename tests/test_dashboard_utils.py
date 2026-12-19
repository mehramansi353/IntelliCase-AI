from io import BytesIO
from zipfile import ZipFile

import pytest

from dashboard.dashboard_utils import (
    get_sample_documents,
    save_uploaded_documents,
    build_case_dataframe,
    create_output_zip
)

from models.batch_model import DocumentFailure
from models.output_model import OutputGenerationResult


class MockUploadedFile(BytesIO):

    def __init__(self, name, content):

        super().__init__(content)

        self.name = name
        self.size = len(content)


def test_get_sample_documents(tmp_path):

    (tmp_path / "complaint.txt").write_text("Complaint")
    (tmp_path / "complaint.pdf").touch()
    (tmp_path / "complaint.docx").touch()
    (tmp_path / "unsupported.exe").touch()

    documents = get_sample_documents(tmp_path)

    assert len(documents) == 3

    assert {file.suffix for file in documents} == {
        ".txt", ".pdf", ".docx"
    }


def test_missing_sample_directory(tmp_path):

    documents = get_sample_documents(
        tmp_path / "missing"
    )

    assert documents == []


def test_save_uploaded_documents(tmp_path):

    uploaded_files = [
        MockUploadedFile("case_001.txt", b"Complaint one"),
        MockUploadedFile("case_002.pdf", b"Sample content")
    ]

    saved_files = save_uploaded_documents(
        uploaded_files,
        tmp_path
    )

    assert len(saved_files) == 2

    assert saved_files[0].read_bytes() == b"Complaint one"

    assert all(file.exists() for file in saved_files)


def test_duplicate_uploaded_filenames(tmp_path):

    uploaded_files = [
        MockUploadedFile("complaint.txt", b"First"),
        MockUploadedFile("complaint.txt", b"Second")
    ]

    saved_files = save_uploaded_documents(
        uploaded_files,
        tmp_path
    )

    assert saved_files[0].name == "complaint.txt"
    assert saved_files[1].name == "complaint_2.txt"

    assert saved_files[0].read_bytes() == b"First"
    assert saved_files[1].read_bytes() == b"Second"


def test_unsupported_uploaded_file(tmp_path):

    uploaded_files = [
        MockUploadedFile("invalid.exe", b"Invalid")
    ]

    with pytest.raises(ValueError):

        save_uploaded_documents(
            uploaded_files,
            tmp_path
        )


def test_uploaded_filename_path_sanitization(tmp_path):

    uploaded_files = [
        MockUploadedFile(
            "../../complaint.txt",
            b"Complaint"
        )
    ]

    saved_files = save_uploaded_documents(
        uploaded_files,
        tmp_path
    )

    assert saved_files[0].parent == tmp_path
    assert saved_files[0].name == "complaint.txt"


def test_build_case_dataframe(sample_batch_result):

    dataframe = build_case_dataframe(
        sample_batch_result
    )

    assert len(dataframe) == 1

    row = dataframe.iloc[0]

    assert row["Customer"] == "Rahul Sharma"
    assert row["Category"] == "Connectivity"
    assert row["Case Status"] == "Escalated"
    assert row["Processing Status"] == "Completed"

    assert bool(row["Complaint"]) is True
    assert bool(row["Email Generated"]) is True


def test_dataframe_includes_ingestion_failure(
    sample_batch_result
):

    sample_batch_result.ingestion_failures.append(
        DocumentFailure(
            file_name="invalid.pdf",
            error_type="DocumentReadError",
            error_message="Unable to read document."
        )
    )

    dataframe = build_case_dataframe(
        sample_batch_result
    )

    assert len(dataframe) == 2

    failure = dataframe[
        dataframe["Document"] == "invalid.pdf"
    ].iloc[0]

    assert failure["Processing Status"] == "Failed"
    assert failure["Category"] == "Unknown"
    assert bool(failure["Email Generated"]) is False


def test_empty_dataframe(sample_batch_result):

    sample_batch_result.cases.clear()

    dataframe = build_case_dataframe(
        sample_batch_result
    )

    assert dataframe.empty
    assert "Document" in dataframe.columns
    assert "Processing Status" in dataframe.columns


def test_create_output_zip(tmp_path):

    structured_directory = tmp_path / "structured_data"

    structured_directory.mkdir()

    json_file = structured_directory / "complaint.json"

    json_file.write_text(
        '{"customer_name": "Rahul Sharma"}',
        encoding="utf-8"
    )

    report_file = tmp_path / "final_report.csv"

    report_file.write_text(
        "customer_name\nRahul Sharma",
        encoding="utf-8"
    )

    output_result = OutputGenerationResult(
        output_directory=tmp_path,
        structured_data_files=[json_file],
        report_file=report_file
    )

    zip_bytes = create_output_zip(output_result)

    with ZipFile(BytesIO(zip_bytes)) as archive:

        assert set(archive.namelist()) == {
            "structured_data/complaint.json",
            "final_report.csv"
        }

        assert archive.testzip() is None

        assert b"Rahul Sharma" in archive.read(
            "structured_data/complaint.json"
        )