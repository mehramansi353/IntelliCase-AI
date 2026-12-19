from pathlib import Path
from time import perf_counter

from models.workflow_model import (
    BatchProcessingResult
)

from services.document_ingestion_service import (
    DocumentIngestionService
)

from workflows.case_processing_workflow import (
    CaseProcessingWorkflow
)

from utils.logger import get_logger


logger = get_logger(__name__)


class BatchProcessingWorkflow:
    """Orchestrate end-to-end processing of multiple documents."""

    def __init__(
        self,
        provider: str | None = None,
        parallel: bool | None = None
    ):

        self.case_workflow = CaseProcessingWorkflow(
            provider=provider,
            parallel=parallel
        )

    def process_batch(
        self,
        directory: str | Path | None = None
    ) -> BatchProcessingResult:

        start_time = perf_counter()

        logger.info(
            "Starting batch workflow | Provider: %s | Mode: %s",
            self.case_workflow.provider,
            self.case_workflow.execution_mode.value
        )

        ingestion_result = (
            DocumentIngestionService.load_documents(directory)
        )

        batch_result = BatchProcessingResult(
            provider=self.case_workflow.provider,
            execution_mode=self.case_workflow.execution_mode,
            ingestion_failures=ingestion_result.failures
        )

        for document in ingestion_result.documents:

            case_result = self.case_workflow.process_document(
                document
            )

            batch_result.cases.append(case_result)

        batch_result.processing_time_seconds = round(
            perf_counter() - start_time,
            3
        )

        logger.info(
            "Batch workflow completed | Total: %s | "
            "Completed: %s | Partial: %s | Failed: %s | "
            "Time: %.3fs",
            batch_result.total_count,
            batch_result.completed_count,
            batch_result.partial_success_count,
            batch_result.failed_count,
            batch_result.processing_time_seconds
        )

        return batch_result