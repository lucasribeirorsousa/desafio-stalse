from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_session
from app.models.ticket import Ticket
from app.schemas.ticket import TicketOut, TicketUpdate
from app.dao.tickets_dao import TicketDAO
from app.services.webhook_service import WebhookService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=list[TicketOut])
async def list_tickets(
    q: str | None = Query(default=None, description="simple text search"),
    session: AsyncSession = Depends(get_session),
):
    """
    List tickets.
    Optionally filter by text via query parameter `q`.
    """
    dao = TicketDAO(session)
    return await dao.list_all(query_filter=q)


@router.patch("/{ticket_id}", response_model=TicketOut)
async def update_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_session),
):
    """
    Update ticket status/priority with transition detection.
    Only triggers webhook when state changes to 'closed' or 'high'.
    """
    dao = TicketDAO(session)
    ticket = await dao.get_by_id(ticket_id)

    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")

    old_status = ticket.status
    old_priority = ticket.priority

    if payload.status is not None:
        ticket.status = payload.status
    if payload.priority is not None:
        ticket.priority = payload.priority

    await dao.commit()
    await dao.refresh(ticket)

    became_closed = (old_status != "closed") and (ticket.status == "closed")
    became_high = (old_priority != "high") and (ticket.priority == "high")

    if became_closed or became_high:
        background_tasks.add_task(WebhookService.dispatch_if_needed, ticket)

    return ticket