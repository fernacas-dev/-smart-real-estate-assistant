from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Smart Real Estate Assistant API"
    app_version: str = "1.0.0"
    environment: str = "development"
    backend_cors_origins: List[str] = Field(default_factory=lambda: ["http://localhost:5173"])

    azure_openai_endpoint: str = ""
    azure_openai_api_key: str = ""
    azure_openai_deployment: str = ""
    azure_openai_embedding_deployment: str = ""
    azure_openai_api_version: str = "2024-10-21"

    azure_search_endpoint: str = ""
    azure_search_api_key: str = ""
    azure_search_index_name: str = "real-estate-rag-index"

    azure_storage_connection_string: str = ""
    azure_storage_container_name: str = "documents"

    use_mock_services: bool = True
    chunk_size: int = 700
    chunk_overlap: int = 120
    retrieval_top_k: int = 5
    uploaded_documents_dir: str = "app/data/uploaded_documents"
    session_store_path: str = "app/data/sessions/session_store.json"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    @property
    def azure_openai_configured(self) -> bool:
        return all(
            [
                self.azure_openai_endpoint,
                self.azure_openai_api_key,
                self.azure_openai_deployment,
                self.azure_openai_embedding_deployment,
            ]
        )

    @property
    def azure_search_configured(self) -> bool:
        return all(
            [
                self.azure_search_endpoint,
                self.azure_search_api_key,
                self.azure_search_index_name,
            ]
        )

    @property
    def azure_storage_configured(self) -> bool:
        return all(
            [
                self.azure_storage_connection_string,
                self.azure_storage_container_name,
            ]
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()


def resolve_path(path_value: str) -> Path:
    raw_path = Path(path_value)
    if raw_path.is_absolute():
        return raw_path
    return Path(__file__).resolve().parents[2] / raw_path
