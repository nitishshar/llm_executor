"""Configuration models and loading."""

import os
from pathlib import Path
from typing import Optional

from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM provider configuration."""

    provider: str = Field(default="openai", description="LLM provider name")
    api_key: Optional[str] = Field(default=None, description="API key for the provider")
    base_url: Optional[str] = Field(default=None, description="Base URL for API calls")
    timeout: float = Field(default=60.0, description="Request timeout in seconds")

    @classmethod
    def from_env(cls) -> "LLMConfig":
        """Load configuration from environment variables."""
        return cls(
            provider=os.getenv("LLM_PROVIDER", "openai"),
            api_key=os.getenv("LLM_API_KEY"),
            base_url=os.getenv("LLM_BASE_URL"),
            timeout=float(os.getenv("LLM_TIMEOUT", "60.0")),
        )


class AppConfig(BaseModel):
    """Application configuration."""

    prompt_packs_dir: Path = Field(
        default=Path("prompt_packs"),
        description="Directory containing prompt definition files",
    )
    output_dir: Path = Field(
        default=Path("output"),
        description="Directory for output files",
    )
    llm_config: LLMConfig = Field(
        default_factory=LLMConfig.from_env,
        description="LLM provider configuration",
    )
    max_retries: int = Field(default=3, description="Maximum retries for LLM calls")
    retry_delay: float = Field(default=1.0, description="Delay between retries in seconds")
    batch_size: Optional[int] = Field(
        default=None,
        description="Batch size for processing (None for sequential)",
    )

    @classmethod
    def default(cls) -> "AppConfig":
        """Create default configuration."""
        return cls()

