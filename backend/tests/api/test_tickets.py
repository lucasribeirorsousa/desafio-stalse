import pytest
from app.models.ticket import Ticket
from tests.helpers import get_ticket_payload


@pytest.mark.asyncio
async def test_list_tickets_with_search_filter(client, db_session):
    """
    Test the text search function (parameter q) in the API (paginated).
    """
    t1 = Ticket(customer_name="Marcos Silva", subject="Duvida", channel="Email", priority="low", status="open")
    t2 = Ticket(customer_name="Ana Oliveira", subject="Erro", channel="Chat", priority="high", status="open")
    db_session.add_all([t1, t2])
    await db_session.commit()

    response = await client.get("/api/v1/tickets?q=Ana&limit=20&offset=0")
    assert response.status_code == 200

    body = response.json()
    assert "items" in body
    assert body["total"] == 1
    assert len(body["items"]) == 1
    assert body["items"][0]["customer_name"] == "Ana Oliveira"

@pytest.mark.asyncio
async def test_update_ticket_partial_payload(client, db_session):
    """
    Ensures that updating only the priority does not affect the current status.
    """
    ticket = Ticket(customer_name="Sérgio", subject="Problema", channel="Email", priority="low", status="open")
    db_session.add(ticket)
    await db_session.commit()

    # Enviamos apenas priority
    response = await client.patch(f"/api/v1/tickets/{ticket.id}", json={"priority": "high"})
    assert response.status_code == 200
    
    await db_session.refresh(ticket)
    assert ticket.priority == "high"
    assert ticket.status == "open"

@pytest.mark.asyncio
async def test_update_ticket_ignores_unauthorized_fields(client, db_session):
    """
    Ensures that only status and priority are changeable.
    """
    ticket = Ticket(customer_name="Cliente Original", subject="Assunto Original", channel="WhatsApp", priority="low", status="open")
    db_session.add(ticket)
    await db_session.commit()
    await db_session.refresh(ticket)

    payload = {
        "status": "closed",
        "customer_name": "Hacker Name",
        "subject": "Assunto Alterado"
    }
    
    response = await client.patch(f"/api/v1/tickets/{ticket.id}", json=payload)
    assert response.status_code == 200
    
    await db_session.refresh(ticket)
    assert ticket.status == "closed"
    assert ticket.customer_name == "Cliente Original"
    assert ticket.subject == "Assunto Original"