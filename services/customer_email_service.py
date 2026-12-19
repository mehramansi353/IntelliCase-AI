from models.document_model import DocumentData
from models.complaint_model import ComplaintData
from models.email_model import CustomerEmailData

from prompts.email_prompt import EMAIL_PROMPT

from services.llm_factory import LLMFactory

from utils.exceptions import EmailGenerationError
from utils.logger import get_logger


logger = get_logger(__name__)


class CustomerEmailService:
    """Generate professional customer complaint response emails."""

    def __init__(self, provider: str | None = None):

        self.provider = provider

        try:

            self.llm = LLMFactory.create_llm(provider)

            self.structured_llm = (
                self.llm.with_structured_output(
                    CustomerEmailData
                )
            )

            self.chain = (
                EMAIL_PROMPT | self.structured_llm
            )

        except Exception as error:

            raise EmailGenerationError(
                "Unable to initialize customer email service."
            ) from error

    def generate_email(
        self,
        document: DocumentData,
        complaint: ComplaintData
    ) -> CustomerEmailData | None:

        if not complaint.is_complaint:

            logger.info(
                "Skipping complaint email for non-complaint case: %s",
                document.file_name
            )

            return None

        logger.info(
            "Starting customer email generation: %s",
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

            if not isinstance(result, CustomerEmailData):

                raise TypeError(
                    "Unexpected email response type."
                )

        except Exception as error:

            logger.error(
                "Customer email generation failed: %s | %s",
                document.file_name,
                type(error).__name__
            )

            raise EmailGenerationError(
                f"Email generation failed for: "
                f"{document.file_name}"
            ) from error

        logger.info(
            "Customer email generation completed: %s",
            document.file_name
        )

        return result