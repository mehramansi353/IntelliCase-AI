from models.document_model import DocumentData
from models.complaint_model import ComplaintData
from models.summary_model import CaseSummaryData

from prompts.summary_prompt import SUMMARY_PROMPT

from services.llm_factory import LLMFactory

from utils.exceptions import SummaryGenerationError
from utils.logger import get_logger


logger = get_logger(__name__)


class CaseSummaryService:
    """Generate internal management case summaries."""

    def __init__(self, provider: str | None = None):

        self.provider = provider

        try:

            self.llm = LLMFactory.create_llm(provider)

            self.structured_llm = (
                self.llm.with_structured_output(
                    CaseSummaryData
                )
            )

            self.chain = (
                SUMMARY_PROMPT | self.structured_llm
            )

        except Exception as error:

            raise SummaryGenerationError(
                "Unable to initialize case summary service."
            ) from error

    def generate_summary(
        self,
        document: DocumentData,
        complaint: ComplaintData
    ) -> CaseSummaryData:

        logger.info(
            "Starting management summary generation: %s",
            document.file_name
        )

        try:

            result = self.chain.invoke(
                {
                    "document_content": document.content,
                    "complaint_data": complaint.model_dump_json(
                        indent=2
                    )
                }
            )

            if not isinstance(result, CaseSummaryData):

                raise TypeError(
                    "Unexpected summary response type."
                )

            if result.current_status != complaint.case_status:

                logger.warning(
                    "Case status mismatch: %s | "
                    "Extracted: %s | Summary: %s",
                    document.file_name,
                    complaint.case_status.value,
                    result.current_status.value
                )

        except Exception as error:

            logger.error(
                "Management summary generation failed: %s | %s",
                document.file_name,
                type(error).__name__
            )

            raise SummaryGenerationError(
                f"Summary generation failed for: "
                f"{document.file_name}"
            ) from error

        logger.info(
            "Management summary generation completed: %s",
            document.file_name
        )

        return result