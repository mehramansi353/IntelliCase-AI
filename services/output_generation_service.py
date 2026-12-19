from collections import Counter
from pathlib import Path

from config.settings import settings

from models.output_model import OutputGenerationResult
from models.workflow_model import BatchProcessingResult

from services.report_generation_service import (
    ReportGenerationService
)

from utils.exceptions import OutputGenerationError
from utils.logger import get_logger


logger = get_logger(__name__)


class OutputGenerationService:

    def __init__(
        self,
        output_directory: str | Path | None = None
    ):

        self.output_directory = Path(
            output_directory
            if output_directory is not None
            else settings.OUTPUT_DIRECTORY
        )

        self.structured_data_directory = (
            self.output_directory / "structured_data"
        )

        self.customer_email_directory = (
            self.output_directory / "customer_emails"
        )

        self.case_summary_directory = (
            self.output_directory / "case_summaries"
        )

    def _prepare_directories(self) -> None:

        directories = [
            self.output_directory,
            self.structured_data_directory,
            self.customer_email_directory,
            self.case_summary_directory
        ]

        for directory in directories:

            directory.mkdir(
                parents=True,
                exist_ok=True
            )

    @staticmethod
    def _write_text(
        file_path: Path,
        content: str
    ) -> None:

        temporary_file = file_path.with_name(
            file_path.name + ".tmp"
        )

        try:

            temporary_file.write_text(
                content,
                encoding="utf-8"
            )

            temporary_file.replace(file_path)

        finally:

            temporary_file.unlink(missing_ok=True)

    def _clear_previous_outputs(self) -> None:

        managed_directories = [
            (self.structured_data_directory, "*.json"),
            (self.customer_email_directory, "*.txt"),
            (self.case_summary_directory, "*.txt")
        ]

        for directory, pattern in managed_directories:

            for file_path in directory.glob(pattern):

                if file_path.is_file():

                    file_path.unlink()

        report_file = (
            self.output_directory / "final_report.csv"
        )

        report_file.unlink(missing_ok=True)

    def generate_outputs(
        self,
        batch_result: BatchProcessingResult
    ) -> OutputGenerationResult:

        logger.info("Starting output generation")

        output_result = OutputGenerationResult(
            output_directory=self.output_directory
        )

        try:

            self._prepare_directories()

            self._clear_previous_outputs()

            stem_counts = Counter(
                Path(case.file_name).stem.casefold()
                for case in batch_result.cases
            )

            used_names = set()

            for case in batch_result.cases:

                source_path = Path(case.file_name)

                file_stem = source_path.stem

                if stem_counts[file_stem.casefold()] > 1:

                    file_stem = (
                        f"{file_stem}_{case.file_type}"
                    )

                base_name = file_stem
                counter = 2

                while file_stem.casefold() in used_names:

                    file_stem = f"{base_name}_{counter}"
                    counter += 1

                used_names.add(file_stem.casefold())

                # Structured complaint data

                if case.complaint_data is not None:

                    file_path = (
                        self.structured_data_directory
                        / f"{file_stem}.json"
                    )

                    self._write_text(
                        file_path,
                        case.complaint_data.model_dump_json(
                            indent=4
                        )
                    )

                    output_result.structured_data_files.append(
                        file_path
                    )

                # Customer email draft

                if case.customer_email is not None:

                    file_path = (
                        self.customer_email_directory
                        / f"{file_stem}.txt"
                    )

                    self._write_text(
                        file_path,
                        case.customer_email.to_text()
                    )

                    output_result.customer_email_files.append(
                        file_path
                    )

                # Management case summary

                if case.case_summary is not None:

                    file_path = (
                        self.case_summary_directory
                        / f"{file_stem}.txt"
                    )

                    self._write_text(
                        file_path,
                        case.case_summary.to_text()
                    )

                    output_result.case_summary_files.append(
                        file_path
                    )

                logger.info(
                    "Output generation completed for: %s",
                    case.file_name
                )

            # Consolidated report

            report_service = ReportGenerationService()

            output_result.report_file = (
                report_service.generate_report(
                    batch_result=batch_result,
                    output_directory=self.output_directory
                )
            )

        except OutputGenerationError:

            raise

        except Exception as error:

            logger.error(
                "Output generation failed | %s",
                type(error).__name__
            )

            raise OutputGenerationError(
                "Unable to generate application outputs."
            ) from error

        logger.info(
            "Output generation completed | "
            "Structured: %s | Emails: %s | "
            "Summaries: %s | Total files: %s",
            output_result.structured_data_count,
            output_result.customer_email_count,
            output_result.case_summary_count,
            output_result.total_files_generated
        )

        return output_result