"""
Application configuration using Pydantic BaseSettings.
All settings are loaded from environment variables or .env file.
"""

from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────────────────
    APP_NAME: str = "Multimodal RAG System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    LOG_LEVEL: str = "INFO"
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]

    # ── API Keys ─────────────────────────────────────────────────────────────
    GROQ_API_KEY: str = ""

    # ── LLM ──────────────────────────────────────────────────────────────────
    GROQ_MODEL: str = "llama3-70b-8192"
    LLM_TEMPERATURE: float = 0.2
    LLM_MAX_TOKENS: int = 1024

    # ── Embeddings ────────────────────────────────────────────────────────────
    TEXT_EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    CLIP_MODEL_NAME: str = "openai/clip-vit-base-patch32"

    # ── ChromaDB ─────────────────────────────────────────────────────────────
    CHROMA_PERSIST_DIR: str = "./chroma_db"
    TEXT_COLLECTION_NAME: str = "text_chunks"
    IMAGE_COLLECTION_NAME: str = "image_chunks"

    # ── Chunking ─────────────────────────────────────────────────────────────
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50

    # ── Retrieval ────────────────────────────────────────────────────────────
    TOP_K_RESULTS: int = 5
    RETRIEVAL_SCORE_THRESHOLD: float = 0.0

    # ── File Upload ──────────────────────────────────────────────────────────
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE_MB: int = 50
    ALLOWED_DOC_EXTENSIONS: List[str] = [".pdf"]
    ALLOWED_IMAGE_EXTENSIONS: List[str] = [".jpg", ".jpeg", ".png", ".webp", ".bmp"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
