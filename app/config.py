"""Environment-based configuration."""
import os
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # API Configuration
    api_title: str = Field(default="VoxAPI", description="API title")
    api_version: str = Field(default="1.0.0", description="API version")
    debug: bool = Field(default=False, description="Debug mode")

    # Server Configuration
    host: str = Field(default="0.0.0.0", description="Server host")
    port: int = Field(default=8000, description="Server port")

    # Audio Configuration
    max_audio_size_mb: int = Field(default=100, description="Maximum audio file size in MB")
    supported_audio_formats: list[str] = Field(
        default_factory=lambda: ["audio/wav", "audio/mpeg", "audio/flac"],
        description="Supported audio MIME types"
    )

    # ASR Configuration
    asr_latency_seconds: float = Field(default=2.0, description="Mock ASR latency in seconds")
    asr_failure_rate: float = Field(default=0.0, description="Mock ASR failure rate (0.0-1.0)")

    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(default="json", description="Log format: json or text")

    class Config:
        env_prefix = "VOX_"
        case_sensitive = False


# Global settings instance
settings = Settings()

