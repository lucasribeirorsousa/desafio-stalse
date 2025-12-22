import pytest
from unittest.mock import patch, MagicMock
from app.services.webhook_service import WebhookService
from app.models.ticket import Ticket

@pytest.mark.asyncio
async def test_dispatch_webhook_high_priority():
    """
    Ensures that the webhook is dispatched when a ticket has high priority.
    """
    ticket = Ticket(id=1, priority="high", status="open", customer_name="Lucas")
    
    with patch("httpx.AsyncClient.post") as mock_post:
        mock_post.return_value = MagicMock(status_code=200)
        mock_post.return_value.raise_for_status = MagicMock()
        
        await WebhookService.dispatch_if_needed(ticket)
        assert mock_post.called