from time import perf_counter

from models.document_model import DocumentData

from models.extraction_model import (
    ExtractionResult,
    ExtractionFailure,
    ExtractionBatchResult
)

from services.structured_extraction_service import (
    StructuredExtractionService
)

from utils.exceptions import StructuredExtractionError
from utils.logger import get_logger


logger = get_logger(__name__)


class BatchExtractionService:
    """Perform structured extraction for multiple documents."""

    def __init__(self, provider: str | None = None):

        self.extraction_service = (
            StructuredExtractionService(provider)
        )

    def extract_documents(
        self,
        documents: list[DocumentData]
    ) -> ExtractionBatchResult:

        batch_result = ExtractionBatchResult()

        logger.info(
            "Starting batch structured extraction | Documents: %s",
            len(documents)
        )

        for document in documents:

            start_time = perf_counter()

            try:

                complaint_data = (
                    self.extraction_service.extract(document)
                )

                processing_time = round(
                    perf_counter() - start_time,
                    3
                )

                batch_result.results.append(
                    ExtractionResult(
                        file_name=document.file_name,
                        complaint_data=complaint_data,
                        processing_time_seconds=processing_time
                    )
                )

            except StructuredExtractionError as error:

                logger.warning(
                    "Extraction failed for document: %s",
                    document.file_name
                )

                batch_result.failures.append(
                    ExtractionFailure(
                        file_name=document.file_name,
                        error_type=type(error).__name__,
                        error_message=str(error)
                    )
                )

        logger.info(
            "Batch extraction completed | Total: %s | "
            "Successful: %s | Failed: %s",
            batch_result.total_count,
            batch_result.successful_count,
            batch_result.failed_count
        )

        return batch_result