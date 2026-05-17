from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app


UPLOAD_FILENAME = "santa-felicidade-garden-home.md"


def test_upload_markdown_and_reingest_exposes_new_property():
    with TestClient(app) as client:
        uploaded_document = """
# Santa Felicidade Garden Home

## Description
A family home with strong outdoor appeal in Curitiba.

## Features
- 3 bedrooms
- 2 bathrooms
- 2 garage spaces

## Amenities
- Pets are allowed
- Private garden

## Rules
- Residential use only

## Location
Located in Santa Felicidade, Curitiba.

## Price
BRL 710,000

## Additional Notes
Suitable for families seeking a garden and pet-friendly policy.
""".strip()
        upload_dir = Path(__file__).resolve().parents[1] / "app" / "data" / "uploaded_documents"
        target_file = upload_dir / UPLOAD_FILENAME

        try:
            upload = client.post(
                "/api/ingest/upload",
                files={"files": (UPLOAD_FILENAME, uploaded_document, "text/markdown")},
            )
            assert upload.status_code == 200

            client.post("/api/ingest")
            properties = client.get("/api/properties")
            payload = properties.json()

            assert any(item["property_name"] == "Santa Felicidade Garden Home" for item in payload["items"])
        finally:
            if target_file.exists():
                target_file.unlink()
            client.post("/api/ingest")


def test_chat_applies_structured_filters_for_pets_and_price():
    with TestClient(app) as client:
        client.post("/api/ingest")
        response = client.post(
            "/api/chat",
            json={"message": "Which properties allow pets and cost under BRL 500000?"},
        )
        payload = response.json()

        assert response.status_code == 200
        assert "Downtown Curitiba Apartment" in payload["answer"]
        assert "Batel Family House" not in payload["answer"]
