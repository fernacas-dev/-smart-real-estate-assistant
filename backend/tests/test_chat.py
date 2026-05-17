from fastapi.testclient import TestClient

from app.main import app


def test_chat_returns_grounded_sources():
    with TestClient(app) as client:
        client.post("/api/ingest")
        response = client.post(
            "/api/chat",
            json={"message": "Which apartments in Curitiba have a balcony and allow pets?"},
        )

        assert response.status_code == 200
        payload = response.json()
        assert "Downtown Curitiba Apartment" in payload["answer"]
        assert payload["sources"]
        assert payload["retrieved_chunks"] >= 1


def test_chat_reuses_session_id_across_turns():
    with TestClient(app) as client:
        client.post("/api/ingest")
        first = client.post(
            "/api/chat",
            json={"message": "Which property includes Wi-Fi?"},
        )
        first_payload = first.json()

        second = client.post(
            "/api/chat",
            json={
                "message": "And which one is the cheapest?",
                "session_id": first_payload["session_id"],
            },
        )
        second_payload = second.json()

        assert second.status_code == 200
        assert second_payload["session_id"] == first_payload["session_id"]
