from models.document_model import DocumentData
from models.complaint_model import ComplaintData

from prompts.extraction_prompt import EXTRACTION_PROMPT

from services.llm_factory import LLMFactory

from utils.exceptions import StructuredExtractionError
from utils.logger import get_logger


logger = get_logger(__name__)


class StructuredExtractionService:
    """Extract structured business information using an LLM."""

    def __init__(self, provider: str | None = None):

        self.provider = provider

        try:

            self.llm = LLMFactory.create_llm(provider)

            self.structured_llm = (
                self.llm.with_structured_output(
                    ComplaintData
                )
            )

            self.chain = (
                EXTRACTION_PROMPT
                | self.structured_llm
            )

        except Exception as error:

            raise StructuredExtractionError(
                "Unable to initialize structured extraction service."
            ) from error

    def extract(
        self,
        document: DocumentData
    ) -> ComplaintData:

        logger.info(
            "Starting structured extraction: %s",
            document.file_name
        )

        try:

            result = self.chain.invoke(
                {
                    "document_content": document.content
                }
            )

            if not isinstance(result, ComplaintData):

                raise TypeError(
                    "Unexpected structured response type."
                )

        except Exception as error:

            logger.error(
                "Structured extraction failed: %s | %s",
                document.file_name,
                type(error).__name__
            )

            raise StructuredExtractionError(
                f"Structured extraction failed for: "
                f"{document.file_name}"
            ) from error

        logger.info(
            "Structured extraction completed: %s",
            document.file_name
        )

        return result