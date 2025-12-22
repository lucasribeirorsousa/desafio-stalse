from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Query
from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_session
from app.models.ticket import Ticket
from app.schemas.ticket import TicketOut, TicketUpdate, TicketListOut
from app.dao.tickets_dao import TicketDAO
from app.services.webhook_service import WebhookService

router = APIRouter(prefix="/tickets", tags=["tickets"])


@router.get("", response_model=TicketListOut)
async def list_tickets(
    q: str | None = Query(default=None, description="simple text search"),
    status: str | None = Query(default=None, description="open|pending|closed"),
    priority: str | None = Query(default=None, description="low|medium|high"),
    channel: str | None = Query(default=None, description="ticket channel"),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    sort: str = Query(default="created_at", description="id|created_at|priority|status|customer_name|channel"),
    order: str = Query(default="desc", description="asc|desc"),
    session: AsyncSession = Depends(get_session),
):
    allowed_sort = {"id", "created_at", "priority", "status", "customer_name", "channel"}
    if sort not in allowed_sort:
        raise HTTPException(status_code=400, detail=f"Invalid sort. Allowed: {sorted(allowed_sort)}")
    if order.lower() not in {"asc", "desc"}:
        raise HTTPException(status_code=400, detail="Invalid order. Use: asc|desc")

    dao = TicketDAO(session)
    items, total = await dao.list_paginated(
        q=q,
        status=status,
        priority=priority,
        channel=channel,
        limit=limit,
        offset=offset,
        sort=sort,
        order=order,
    )

    return TicketListOut(items=items, total=total, limit=limit, offset=offset)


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