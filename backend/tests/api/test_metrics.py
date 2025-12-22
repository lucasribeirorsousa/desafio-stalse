import pytest
from unittest.mock import patch

@pytest.mark.asyncio
async def test_get_metrics_endpoint_success(client):
    """
    Tests whether the API returns the metrics in the correct format expected.
    """
    mock_response = {
        "tickets_per_day": [{"date": "2025-01-01", "count": 10}],
        "top_categories": [{"category": "Billing", "count": 5}]
    }

    with patch("app.services.metrics_service.MetricsService.query", return_value=mock_response):
        response = await client.get("/api/v1/metrics?limit=10&from=2025-01-01")
        
        assert response.status_code == 200
        data = response.json()
        assert "tickets_per_day" in data
        assert data["top_categories"][0]["category"] == "Billing"

@pytest.mark.asyncio
async def test_get_metrics_file_not_found(client):
    """
    Tests error handling in case the metrics file does not exist (Error 404).
    """
    with patch("app.services.metrics_service.MetricsService.query", side_effect=FileNotFoundError("Arquivo não encontrado")):
        response = await client.get("/api/v1/metrics")
        assert response.status_code == 404
        assert response.json()["detail"] == "Arquivo não encontrado"