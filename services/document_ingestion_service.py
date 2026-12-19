
from pathlib import Path

from config.settings import settings
from loaders.document_loader import DocumentLoader
from models.batch_model import (
    BatchResult,
    DocumentFailure
)
from utils.exceptions import (
    DocumentError,
    DocumentReadError
)
from utils.logger import get_logger


logger = get_logger(__name__)


class DocumentIngestionService:

    @staticmethod
    def load_documents(
        directory: str | Path | None = None
    ) -> BatchResult:

        input_directory = Path(
            directory
            if directory is not None
            else settings.INPUT_DIRECTORY
        )

        if not input_directory.is_dir():
            raise DocumentReadError(
                f"Invalid input directory: "
                f"{input_directory}"
            )

        logger.info(
            "Starting batch document ingestion"
        )

        batch_result = BatchResult()

        try:
            files = sorted(
                file_path
                for file_path in input_directory.iterdir()
                if file_path.is_file()
            )
        except OSError as error:
            raise DocumentReadError(
                "Unable to access input directory."
            ) from error

        for file_path in files:

            try:

                document = DocumentLoader.load_document(
                    file_path
                )

                batch_result.documents.append(document)

            except DocumentError as error:

                logger.warning(
                    "Document processing failed: %s | %s",
                    file_path.name,
                    type(error).__name__
                )

                batch_result.failures.append(
                    DocumentFailure(
                        file_name=file_path.name,
                        error_type=type(error).__name__,
                        error_message=str(error)
                    )
                )

        logger.info(
            "Batch ingestion completed | "
            "Total: %d | Successful: %d | Failed: %d",
            batch_result.total_count,
            batch_result.successful_count,
            batch_result.failed_count
        )

        return batch_result
