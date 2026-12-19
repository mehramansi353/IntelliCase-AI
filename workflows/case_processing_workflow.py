from concurrent.futures import ThreadPoolExecutor
from time import perf_counter
from typing import Callable, TypeVar

from config.settings import settings

from models.document_model import DocumentData

from models.enums import (
    ExecutionMode,
    TaskStatus,
    ProcessingStatus
)

from models.workflow_model import (
    TaskExecutionResult,
    CaseProcessingResult
)

from services.structured_extraction_service import (
    StructuredExtractionService
)

from services.customer_email_service import (
    CustomerEmailService
)

from services.case_summary_service import (
    CaseSummaryService
)

from utils.logger import get_logger


logger = get_logger(__name__)

T = TypeVar("T")


class CaseProcessingWorkflow:
    """Orchestrate all AI tasks for an individual customer case."""

    EXTRACTION_TASK = "Structured Extraction"
    EMAIL_TASK = "Customer Email Generation"
    SUMMARY_TASK = "Management Summary Generation"

    def __init__(
        self,
        provider: str | None = None,
        parallel: bool | None = None
    ):

        self.provider = (
            provider or settings.LLM_PROVIDER
        ).strip().lower()

        self.parallel = (
            parallel
            if parallel is not None
            else settings.ENABLE_PARALLEL_PROCESSING
        )

        self.execution_mode = (
            ExecutionMode.PARALLEL
            if self.parallel
            else ExecutionMode.SEQUENTIAL
        )

        self.extraction_service = StructuredExtractionService(
            self.provider
        )

        self.email_service = CustomerEmailService(
            self.provider
        )

        self.summary_service = CaseSummaryService(
            self.provider
        )

    @staticmethod
    def _execute_task(
        task_name: str,
        operation: Callable[[], T]
    ) -> tuple[T | None, TaskExecutionResult]:

        start_time = perf_counter()

        try:

            result = operation()

            return result, TaskExecutionResult(
                task_name=task_name,
                status=TaskStatus.SUCCESS,
                processing_time_seconds=round(
                    perf_counter() - start_time,
                    3
                )
            )

        except Exception as error:

            logger.error(
                "Workflow task failed: %s | %s",
                task_name,
                type(error).__name__
            )

            return None, TaskExecutionResult(
                task_name=task_name,
                status=TaskStatus.FAILED,
                processing_time_seconds=round(
                    perf_counter() - start_time,
                    3
                ),
                error_type=type(error).__name__,
                error_message=str(error)
            )

    @staticmethod
    def _skip_task(
        task_name: str,
        reason: str
    ) -> TaskExecutionResult:

        return TaskExecutionResult(
            task_name=task_name,
            status=TaskStatus.SKIPPED,
            error_message=reason
        )

    def process_document(
        self,
        document: DocumentData
    ) -> CaseProcessingResult:

        start_time = perf_counter()

        logger.info(
            "Starting case workflow: %s | Mode: %s",
            document.file_name,
            self.execution_mode.value
        )

        result = CaseProcessingResult(
            file_name=document.file_name,
            file_type=document.file_type,
            provider=self.provider,
            execution_mode=self.execution_mode,
            processing_status=ProcessingStatus.FAILED
        )

        # Task 1: Structured extraction

        complaint, extraction_task = self._execute_task(
            self.EXTRACTION_TASK,
            lambda: self.extraction_service.extract(document)
        )

        result.task_results.append(extraction_task)

        # Downstream tasks depend on successful extraction.

        if complaint is None:

            result.task_results.extend(
                [
                    self._skip_task(
                        self.EMAIL_TASK,
                        "Structured extraction failed."
                    ),
                    self._skip_task(
                        self.SUMMARY_TASK,
                        "Structured extraction failed."
                    )
                ]
            )

            result.processing_time_seconds = round(
                perf_counter() - start_time,
                3
            )

            logger.warning(
                "Case workflow failed during extraction: %s",
                document.file_name
            )

            return result

        result.complaint_data = complaint

        # Tasks 2 and 3: Email and summary generation

        if not complaint.is_complaint:

            email = None

            email_task = self._skip_task(
                self.EMAIL_TASK,
                "Document is not a customer complaint."
            )

            summary, summary_task = self._execute_task(
                self.SUMMARY_TASK,
                lambda: self.summary_service.generate_summary(
                    document,
                    complaint
                )
            )

        elif self.parallel:

            with ThreadPoolExecutor(max_workers=2) as executor:

                email_future = executor.submit(
                    self._execute_task,
                    self.EMAIL_TASK,
                    lambda: self.email_service.generate_email(
                        document,
                        complaint
                    )
                )

                summary_future = executor.submit(
                    self._execute_task,
                    self.SUMMARY_TASK,
                    lambda: self.summary_service.generate_summary(
                        document,
                        complaint
                    )
                )

                email, email_task = email_future.result()

                summary, summary_task = summary_future.result()

        else:

            email, email_task = self._execute_task(
                self.EMAIL_TASK,
                lambda: self.email_service.generate_email(
                    document,
                    complaint
                )
            )

            summary, summary_task = self._execute_task(
                self.SUMMARY_TASK,
                lambda: self.summary_service.generate_summary(
                    document,
                    complaint
                )
            )

        result.customer_email = email

        result.case_summary = summary

        result.task_results.extend(
            [email_task, summary_task]
        )

        # Cross-task consistency validation

        if (
            summary is not None
            and summary.current_status != complaint.case_status
        ):

            warning = (
                "Case status mismatch: "
                f"extraction={complaint.case_status.value}, "
                f"summary={summary.current_status.value}"
            )

            result.warnings.append(warning)

        # Determine overall workflow status

        has_failed_task = any(
            task.status == TaskStatus.FAILED
            for task in result.task_results
        )

        result.processing_status = (
            ProcessingStatus.PARTIAL_SUCCESS
            if has_failed_task
            else ProcessingStatus.COMPLETED
        )

        result.processing_time_seconds = round(
            perf_counter() - start_time,
            3
        )

        logger.info(
            "Case workflow completed: %s | Status: %s | Time: %.3fs",
            document.file_name,
            result.processing_status.value,
            result.processing_time_seconds
        )

        return result