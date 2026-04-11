"""Application settings using pydantic-settings."""

from functools import lru_cache
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # LLM Configuration
    zhipu_api_key: str = ""  # Must be set via ZHIPU_API_KEY environment variable
    zhipu_api_base: str = "https://open.bigmodel.cn/api/paas/v4/"
    zhipu_model: str = "glm-5"

    # Database Configuration
    database_url: Optional[str] = None

    # Storage Configuration
    reports_dir: str = "./reports"
    temp_dir: str = "./temp"

    # Skills Configuration
    enable_skills: bool = False  # Default to False

    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_debug: bool = False

    @property
    def llm_config(self) -> dict:
        """Get LLM configuration for LangChain."""
        return {
            "model": self.zhipu_model,
            "api_key": self.zhipu_api_key,
            "base_url": self.zhipu_api_base,
        }


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
