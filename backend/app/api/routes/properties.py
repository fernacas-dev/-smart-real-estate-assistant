from fastapi import APIRouter, Depends

from app.dependencies import get_search_service
from app.domain.schemas import PropertiesResponse, PropertySummary
from app.services.search_service import SearchService

router = APIRouter(tags=["properties"])


@router.get("/properties", response_model=PropertiesResponse)
def list_properties(search_service: SearchService = Depends(get_search_service)) -> PropertiesResponse:
    items = [PropertySummary(**item) for item in search_service.list_properties()]
    return PropertiesResponse(total=len(items), items=items)
