"""
Integration tests for the API endpoints (using TestClient).
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    with patch("app.api.routes.health.VectorStoreService") as mock_vs:
        mock_vs.return_value.get_stats.return_value = {
            "text_chunks": 0,
            "image_chunks": 0,
            "total_documents": 0,
            "total_images": 0,
        }
        response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "version" in data


def test_stats_endpoint():
    with patch("app.api.routes.health.VectorStoreService") as mock_vs:
        mock_vs.return_value.get_stats.return_value = {
            "text_chunks": 10,
            "image_chunks": 5,
            "total_documents": 2,
            "total_images": 3,
        }
        response = client.get("/api/v1/stats")
    assert response.status_code == 200
    data = response.json()
    assert data["text_chunks"] == 10


def test_query_endpoint_missing_body():
    response = client.post("/api/v1/rag/query", json={})
    assert response.status_code == 422


def test_document_upload_wrong_type():
    response = client.post(
        "/api/v1/documents/upload",
        files={"file": ("test.txt", b"some text content", "text/plain")},
    )
    assert response.status_code == 415
