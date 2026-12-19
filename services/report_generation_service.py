import csv

from pathlib import Path

from models.enums import ProcessingStatus, TaskStatus

from models.workflow_model import (
    BatchProcessingResult,
    CaseProcessingResult
)

from utils.exceptions import OutputGenerationError
from utils.logger import get_logger


logger = get_logger(__name__)


class ReportGenerationService:

    REPORT_COLUMNS = [
        "file_name",
        "file_type",
        "customer_name",
        "email",
        "phone_number",
        "product_service",
        "complaint_category",
        "issue_description",
        "resolution_provided",
        "is_complaint",
        "escalation_required",
        "supporting_document_available",
        "case_status",
        "processing_status",
        "provider",
        "execution_mode",
        "extraction_status",
        "email_status",
        "summary_status",
        "email_generated",
        "summary_generated",
        "recommended_next_action",
        "processing_time_seconds",
        "warnings",
        "error_details",
        "processed_at"
    ]

    @staticmethod
    def _get_task_status(
        case: CaseProcessingResult,
        task_name: str
    ) -> str:

        for task in case.task_results:

            if task.task_name == task_name:

                return task.status.value

        return ""

    @staticmethod
    def _safe_csv_value(value):

        # Prevent spreadsheet formula injection
        # from untrusted document content.

        if isinstance(value, str):

            if value.lstrip().startswith(
                ("=", "+", "-", "@")
            ):

                return "'" + value

            if value.startswith(
                ("\t", "\r", "\n")
            ):

                return "'" + value

        return value

    def _build_case_row(
        self,
        case: CaseProcessingResult
    ) -> dict:

        complaint = case.complaint_data

        summary = case.case_summary

        error_details = " | ".join(
            f"{task.task_name}: {task.error_message}"
            for task in case.task_results
            if task.status == TaskStatus.FAILED
        )

        return {
            "file_name": case.file_name,

            "file_type": case.file_type,

            "customer_name": (
                complaint.customer_name
                if complaint else None
            ),

            "email": (
                complaint.email
                if complaint else None
            ),

            "phone_number": (
                complaint.phone_number
                if complaint else None
            ),

            "product_service": (
                complaint.product_service
                if complaint else None
            ),

            "complaint_category": (
                complaint.complaint_category.value
                if complaint else None
            ),

            "issue_description": (
                complaint.issue_description
                if complaint else None
            ),

            "resolution_provided": (
                complaint.resolution_provided
                if complaint else None
            ),

            "is_complaint": (
                complaint.is_complaint
                if complaint else None
            ),

            "escalation_required": (
                complaint.escalation_required
                if complaint else None
            ),

            "supporting_document_available": (
                complaint.supporting_document_available
                if complaint else None
            ),

            "case_status": (
                complaint.case_status.value
                if complaint else None
            ),

            "processing_status": (
                case.processing_status.value
            ),

            "provider": case.provider,

            "execution_mode": case.execution_mode.value,

            "extraction_status": self._get_task_status(
                case,
                "Structured Extraction"
            ),

            "email_status": self._get_task_status(
                case,
                "Customer Email Generation"
            ),

            "summary_status": self._get_task_status(
                case,
                "Management Summary Generation"
            ),

            "email_generated": (
                case.customer_email is not None
            ),

            "summary_generated": (
                case.case_summary is not None
            ),

            "recommended_next_action": (
                summary.recommended_next_action
                if summary else None
            ),

            "processing_time_seconds": (
                case.processing_time_seconds
            ),

            "warnings": " | ".join(case.warnings),

            "error_details": error_details,

            "processed_at": (
                case.processed_at.isoformat()
            )
        }

    def generate_report(
        self,
        batch_result: BatchProcessingResult,
        output_directory: str | Path
    ) -> Path:

        output_directory = Path(output_directory)

        report_file = (
            output_directory / "final_report.csv"
        )

        temporary_file = (
            output_directory / "final_report.csv.tmp"
        )

        logger.info("Starting consolidated CSV reporting")

        try:

            output_directory.mkdir(
                parents=True,
                exist_ok=True
            )

            rows = [
                self._build_case_row(case)
                for case in batch_result.cases
            ]

            # Include documents that failed during ingestion.

            for failure in batch_result.ingestion_failures:

                rows.append({
                    "file_name": failure.file_name,

                    "file_type": (
                        Path(failure.file_name)
                        .suffix.lower()
                        .lstrip(".")
                    ),

                    "processing_status": (
                        ProcessingStatus.FAILED.value
                    ),

                    "provider": batch_result.provider,

                    "execution_mode": (
                        batch_result.execution_mode.value
                    ),

                    "extraction_status": (
                        TaskStatus.SKIPPED.value
                    ),

                    "email_status": (
                        TaskStatus.SKIPPED.value
                    ),

                    "summary_status": (
                        TaskStatus.SKIPPED.value
                    ),

                    "email_generated": False,

                    "summary_generated": False,

                    "error_details": (
                        f"{failure.error_type}: "
                        f"{failure.error_message}"
                    ),

                    "processed_at": (
                        batch_result.processed_at.isoformat()
                    )
                })

            with temporary_file.open(
                mode="w",
                encoding="utf-8-sig",
                newline=""
            ) as csv_file:

                writer = csv.DictWriter(
                    csv_file,
                    fieldnames=self.REPORT_COLUMNS
                )

                writer.writeheader()

                for row in rows:

                    safe_row = {
                        key: self._safe_csv_value(value)
                        for key, value in row.items()
                    }

                    writer.writerow(safe_row)

            temporary_file.replace(report_file)

        except Exception as error:

            logger.error(
                "CSV report generation failed | %s",
                type(error).__name__
            )

            raise OutputGenerationError(
                "Unable to generate consolidated CSV report."
            ) from error

        finally:

            temporary_file.unlink(missing_ok=True)

        logger.info(
            "CSV report generated | Records: %s",
            len(rows)
        )

        return report_file