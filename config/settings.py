import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")


class Settings:

    # Application configuration
    APP_NAME = os.getenv("APP_NAME", "IntelliCase AI")
    APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

    # LLM provider configuration
    LLM_PROVIDER = os.getenv(
        "LLM_PROVIDER", "openai"
    ).strip().lower()

    # OpenAI configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv(
        "OPENAI_MODEL", "gpt-4.1-mini"
    )

    # Gemini configuration
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")
    GEMINI_MODEL = os.getenv(
        "GEMINI_MODEL",
        "gemini-3.1-flash-lite"
    )

    # Common LLM configuration
    LLM_TEMPERATURE = float(
        os.getenv("LLM_TEMPERATURE", "0")
    )

    LLM_MAX_RETRIES = int(
        os.getenv("LLM_MAX_RETRIES", "3")
    )

    LLM_TIMEOUT = int(
        os.getenv("LLM_TIMEOUT", "60")
    )

    # Workflow configuration
    ENABLE_PARALLEL_PROCESSING = (
        os.getenv(
            "ENABLE_PARALLEL_PROCESSING", "true"
        ).strip().lower() == "true"
    )

    # Directory configuration
    INPUT_DIRECTORY = BASE_DIR / os.getenv(
        "INPUT_DIRECTORY", "data"
    )

    OUTPUT_DIRECTORY = BASE_DIR / os.getenv(
        "OUTPUT_DIRECTORY", "output"
    )

    LOG_DIRECTORY = BASE_DIR / os.getenv(
        "LOG_DIRECTORY", "logs"
    )

    # Logging configuration
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


settings = Settings()