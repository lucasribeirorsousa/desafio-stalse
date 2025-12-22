import pytest
from app.dao.tickets_dao import TicketDAO
from app.models.ticket import Ticket

@pytest.mark.asyncio
async def test_list_all_tickets(db_session):
    """
    Ensures that TicketDAO.list_all returns persisted tickets from the database.
    """
    ticket = Ticket(customer_name="Lucas", subject="Teste", channel="Email", priority="low", status="open")
    db_session.add(ticket)
    await db_session.commit()
    
    dao = TicketDAO(db_session)
    tickets = await dao.list_all()
    
    assert len(tickets) > 0
    assert tickets[0].customer_name == "Lucas"