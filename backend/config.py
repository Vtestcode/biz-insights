"""
Application configuration.
All settings are loaded from environment variables with sensible defaults.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # OpenAI
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Data limits
    max_sample_rows: int = 50        # rows included in LLM prompts
    max_upload_mb: int = 50          # max file upload size in megabytes

    # Server (PORT is set by Heroku at runtime)
    port: int = 8000

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
