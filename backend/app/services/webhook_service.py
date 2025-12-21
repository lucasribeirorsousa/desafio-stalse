import httpx
import logging
import asyncio
from app.models.ticket import Ticket
from app.config.settings import settings

logger = logging.getLogger(__name__)

class WebhookService:
    """
    Service responsible for notifying n8n when:
    - status becomes 'closed'
    - priority becomes 'high'
    """

    @staticmethod
    async def dispatch_if_needed(ticket: Ticket) -> None:
        """
        Actually sends the async POST to n8n.
        Triggered as a background task to ensure high performance.
        """
        if ticket.status == "closed" or ticket.priority == "high":
            payload = {
                "ticket_id": ticket.id,
                "status": ticket.status,
                "priority": ticket.priority,
                "customer_name": ticket.customer_name,
            }
            
            url = settings.n8n_webhook_url 

            async with httpx.AsyncClient(timeout=5) as client:
                try:
                    logger.info(f"Sending webhook for ticket {ticket.id}...")
                    response = await client.post(url, json=payload)
                    
                    response.raise_for_status()
                    
                    logger.info(f"Webhook delivered successfully for ticket {ticket.id}. Status: {response.status_code}")
                except httpx.HTTPStatusError as e:
                    logger.error(f"n8n returned error {e.response.status_code} for ticket {ticket.id}")
                except Exception as e:
                    logger.error(f"Failed to connect to n8n for ticket {ticket.id}: {str(e)}")