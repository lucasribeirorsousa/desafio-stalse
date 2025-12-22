import pytest
from unittest.mock import patch
from app.services.metrics_service import MetricsService

def test_calculate_top_categories_logic():
    """
    Validates that the MetricsService correctly returns the top categories ordered by count.
    """
    service = MetricsService(metrics_path="dummy.parquet")
    
    mock_data = [
        {"metric": "top_categories", "category": "Billing", "count": 10},
        {"metric": "top_categories", "category": "Tech", "count": 5}
    ]
    
    with patch.object(MetricsService, '_read_data', return_value=mock_data):
        result = service.query()
        assert result["top_categories"][0]["category"] == "Billing"
        assert result["top_categories"][0]["count"] == 10