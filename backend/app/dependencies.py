from functools import lru_cache

from app.core.config import get_settings
from app.services.ingestion_service import IngestionService
from app.services.openai_service import OpenAIService
from app.services.rag_service import RagService
from app.services.search_service import SearchService
from app.services.session_service import SessionService
from app.services.storage_service import StorageService


@lru_cache
def get_openai_service() -> OpenAIService:
    return OpenAIService(get_settings())


@lru_cache
def get_search_service() -> SearchService:
    return SearchService(get_settings())


@lru_cache
def get_storage_service() -> StorageService:
    return StorageService(get_settings())


@lru_cache
def get_session_service() -> SessionService:
    return SessionService(get_settings())


@lru_cache
def get_ingestion_service() -> IngestionService:
    return IngestionService(
        settings=get_settings(),
        openai_service=get_openai_service(),
        search_service=get_search_service(),
        storage_service=get_storage_service(),
    )


@lru_cache
def get_rag_service() -> RagService:
    return RagService(
        settings=get_settings(),
        openai_service=get_openai_service(),
        search_service=get_search_service(),
        session_service=get_session_service(),
    )
