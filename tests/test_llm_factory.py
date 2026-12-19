from unittest.mock import patch

import pytest

from config.settings import settings
from services.llm_factory import LLMFactory


def test_openai_provider(monkeypatch):

    monkeypatch.setattr(
        settings, "OPENAI_API_KEY", "dummy-test-key"
    )

    with patch(
        "services.llm_factory.ChatOpenAI"
    ) as mock_openai:

        llm = LLMFactory.create_llm("openai")

        mock_openai.assert_called_once()

        assert llm is mock_openai.return_value


def test_gemini_provider(monkeypatch):

    monkeypatch.setattr(
        settings, "GOOGLE_API_KEY", "dummy-test-key"
    )

    with patch(
        "services.llm_factory.ChatGoogleGenerativeAI"
    ) as mock_gemini:

        llm = LLMFactory.create_llm("gemini")

        mock_gemini.assert_called_once()

        assert llm is mock_gemini.return_value


def test_invalid_provider():

    with pytest.raises(
        ValueError, match="Unsupported LLM provider"
    ):
        LLMFactory.create_llm("invalid")


def test_missing_openai_api_key(monkeypatch):

    monkeypatch.setattr(
        settings, "OPENAI_API_KEY", ""
    )

    with pytest.raises(
        ValueError, match="OPENAI_API_KEY is missing"
    ):
        LLMFactory.create_llm("openai")


def test_missing_gemini_api_key(monkeypatch):

    monkeypatch.setattr(
        settings, "GOOGLE_API_KEY", ""
    )

    with pytest.raises(
        ValueError, match="GOOGLE_API_KEY is missing"
    ):
        LLMFactory.create_llm("gemini")