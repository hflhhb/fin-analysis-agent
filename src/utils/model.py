"""Shared model utilities."""

from typing import Optional

from langchain_openai import ChatOpenAI
from pydantic import SecretStr

from src.config import get_settings

_model_instance: Optional[ChatOpenAI] = None


def get_model() -> ChatOpenAI:
    """Get the configured LLM model (cached singleton).

    Returns:
        ChatOpenAI instance configured with Zhipu settings
    """
    global _model_instance
    if _model_instance is None:
        settings = get_settings()
        _model_instance = ChatOpenAI(
            model=settings.zhipu_model,
            api_key=SecretStr(settings.zhipu_api_key),
            base_url=settings.zhipu_api_base,
        )
    return _model_instance
