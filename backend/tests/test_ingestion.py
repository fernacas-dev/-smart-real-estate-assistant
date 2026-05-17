from app.core.config import get_settings
from app.dependencies import get_ingestion_service, get_search_service


def test_ingestion_indexes_all_sample_properties():
    settings = get_settings()
    assert settings.use_mock_services is True

    result = get_ingestion_service().ingest()
    properties = get_search_service().list_properties()

    property_names = {item["property_name"] for item in properties}

    assert result["documents_processed"] >= 5
    assert result["indexed"] >= 5
    assert len(properties) >= 5
    assert "Downtown Curitiba Apartment" in property_names
    assert "Batel Family House" in property_names
