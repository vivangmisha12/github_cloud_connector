from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
	"""Application settings loaded from environment variables."""

	github_pat: str = Field(..., alias="GITHUB_PAT")
	github_api_base_url: str = Field(
		default="https://api.github.com", alias="GITHUB_API_BASE_URL"
	)
	request_timeout_seconds: float = Field(default=20.0, alias="REQUEST_TIMEOUT_SECONDS")

	model_config = SettingsConfigDict(
		env_file=".env",
		env_file_encoding="utf-8",
		extra="ignore",
		populate_by_name=True,
	)


@lru_cache
def get_settings() -> Settings:
	return Settings()
