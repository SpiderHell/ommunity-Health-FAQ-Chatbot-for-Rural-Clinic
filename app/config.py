"""Pydantic settings for Community Health Chatbot."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application configuration."""

    anthropic_api_key: str
    anthropic_model: str = "claude-3-5-sonnet-20241022"
    app_env: str = "development"
    debug: bool = False

    vector_store_path: str = "./data/vector_store"
    documents_path: str = "./data/documents"
    embedding_model: str = "all-MiniLM-L6-v2"

    chunk_size: int = 800
    chunk_overlap: int = 150
    top_k_retrieval: int = 5
    min_confidence: float = 0.7
    enable_hindi: bool = True

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()
