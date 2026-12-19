from io import BytesIO
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

import pandas as pd

from models.workflow_model import BatchProcessingResult
from models.output_model import OutputGenerationResult

from utils.logger import get_logger


logger = get_logger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}


def get_sample_documents(
    directory: str | Path
) -> list[Path]:

    directory = Path(directory)

    if not directory.is_dir():

        return []

    return sorted(
        file_path
        for file_path in directory.iterdir()
        if file_path.is_file()
        and file_path.suffix.lower() in SUPPORTED_EXTENSIONS
    )


def save_uploaded_documents(
    uploaded_files,
    destination: str | Path
) -> list[Path]:

    destination = Path(destination)

    destination.mkdir(
        parents=True,
        exist_ok=True
    )

    saved_files = []

    used_names = {
        path.name.casefold()
        for path in destination.iterdir()
    }

    for uploaded_file in uploaded_files:

        # Remove any directory components from the filename.

        file_name = Path(
            uploaded_file.name.replace("\\", "/")
        ).name

        source_path = Path(file_name)

        extension = source_path.suffix.lower()

        if extension not in SUPPORTED_EXTENSIONS:

            raise ValueError(
                f"Unsupported file type: {file_name}"
            )

        file_stem = source_path.stem

        counter = 2

        while file_name.casefold() in used_names:

            file_name = (
                f"{file_stem}_{counter}{extension}"
            )

            counter += 1

        used_names.add(file_name.casefold())

        file_path = destination / file_name

        file_path.write_bytes(
            uploaded_file.getbuffer()
        )

        saved_files.append(file_path)

        logger.info(
            "Uploaded document saved: %s",
            file_name
        )

    return saved_files


def build_case_dataframe(
    batch_result: BatchProcessingResult
) -> pd.DataFrame:

    columns = [
        "Document",
        "Customer",
        "Category",
        "Case Status",
        "Processing Status",
        "Complaint",
        "Escalation Required",
        "Supporting Document",
        "Email Generated",
        "Summary Generated",
        "Processing Time (s)"
    ]

    rows = []

    for case in batch_result.cases:

        complaint = case.complaint_data

        rows.append({
            "Document": case.file_name,

            "Customer": (
                complaint.customer_name or "Not available"
                if complaint else "Not available"
            ),

            "Category": (
                complaint.complaint_category.value
                if complaint else "Unknown"
            ),

            "Case Status": (
                complaint.case_status.value
                if complaint else "Unknown"
            ),

            "Processing Status": (
                case.processing_status.value
            ),

            "Complaint": (
                complaint.is_complaint
                if complaint else None
            ),

            "Escalation Required": (
                complaint.escalation_required
                if complaint else None
            ),

            "Supporting Document": (
                complaint.supporting_document_available
                if complaint else None
            ),

            "Email Generated": (
                case.customer_email is not None
            ),

            "Summary Generated": (
                case.case_summary is not None
            ),

            "Processing Time (s)": (
                case.processing_time_seconds
            )
        })

    for failure in batch_result.ingestion_failures:

        rows.append({
            "Document": failure.file_name,
            "Customer": "Not available",
            "Category": "Unknown",
            "Case Status": "Unknown",
            "Processing Status": "Failed",
            "Complaint": None,
            "Escalation Required": None,
            "Supporting Document": None,
            "Email Generated": False,
            "Summary Generated": False,
            "Processing Time (s)": None
        })

    return pd.DataFrame(
        rows,
        columns=columns
    )


def create_output_zip(
    output_result: OutputGenerationResult
) -> bytes:

    buffer = BytesIO()

    generated_files = [
        *output_result.structured_data_files,
        *output_result.customer_email_files,
        *output_result.case_summary_files
    ]

    if output_result.report_file is not None:

        generated_files.append(
            output_result.report_file
        )

    with ZipFile(
        buffer,
        mode="w",
        compression=ZIP_DEFLATED
    ) as zip_file:

        for file_path in generated_files:

            archive_name = file_path.relative_to(
                output_result.output_directory
            )

            zip_file.write(
                file_path,
                arcname=archive_name.as_posix()
            )

    return buffer.getvalue()