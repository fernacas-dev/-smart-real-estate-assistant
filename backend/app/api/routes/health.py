from fastapi import APIRouter, Depends

from app.core.config import Settings, get_settings
from app.domain.schemas import HealthResponse

router = APIRouter(tags=["health"])


@router.get("/health", response_model=HealthResponse)
def get_health(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        environment=settings.environment,
        azure_openai_configured=settings.azure_openai_configured,
        azure_search_configured=settings.azure_search_configured,
        azure_storage_configured=settings.azure_storage_configured,
        use_mock_services=settings.use_mock_services,
    )
