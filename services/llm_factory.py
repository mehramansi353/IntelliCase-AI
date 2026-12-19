from langchain_core.language_models.chat_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI

from config.settings import settings
from utils.logger import get_logger


logger = get_logger(__name__)


class LLMFactory:

    @staticmethod
    def create_llm(
        provider: str | None = None
    ) -> BaseChatModel:

        selected_provider = (
            provider or settings.LLM_PROVIDER
        ).strip().lower()

        logger.info(
            "Initializing LLM provider: %s",
            selected_provider
        )

        if selected_provider == "openai":

            if not settings.OPENAI_API_KEY.strip():
                raise ValueError(
                    "OPENAI_API_KEY is missing."
                )

            return ChatOpenAI(
                model=settings.OPENAI_MODEL,
                api_key=settings.OPENAI_API_KEY,
                temperature=settings.LLM_TEMPERATURE,
                max_retries=settings.LLM_MAX_RETRIES,
                timeout=settings.LLM_TIMEOUT
            )

        elif selected_provider == "gemini":

            if not settings.GOOGLE_API_KEY.strip():
                raise ValueError(
                    "GOOGLE_API_KEY is missing."
                )

            return ChatGoogleGenerativeAI(
                model=settings.GEMINI_MODEL,
                google_api_key=settings.GOOGLE_API_KEY,
                temperature=settings.LLM_TEMPERATURE,
                max_retries=settings.LLM_MAX_RETRIES,
                timeout=settings.LLM_TIMEOUT
            )

        else:
            raise ValueError(
                f"Unsupported LLM provider: "
                f"{selected_provider}. "
                "Supported providers: openai, gemini."
            )