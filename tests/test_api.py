from fastapi.testclient import TestClient

from app.main import app, service


client = TestClient(app)


def test_health() -> None:
    assert client.get("/health").json() == {"status": "ok"}


def test_og_image_is_served() -> None:
    response = client.get("/og.jpg")
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"


def test_ingest_and_query_returns_citation() -> None:
    service.retriever._chunks = []
    response = client.post(
        "/documents",
        json={
            "id": "ops",
            "title": "Operations",
            "text": "Backups are retained for 30 days and tested every quarter.",
        },
    )
    assert response.status_code == 201

    result = client.post("/query", json={"question": "How long are backups retained?"})
    assert result.status_code == 200
    payload = result.json()
    assert payload["grounded"] is True
    assert payload["citations"][0]["document_id"] == "ops"


def test_query_without_context_abstains() -> None:
    service.retriever._chunks = []
    result = client.post("/query", json={"question": "Unknown policy?"}).json()
    assert result["grounded"] is False
    assert result["citations"] == []

