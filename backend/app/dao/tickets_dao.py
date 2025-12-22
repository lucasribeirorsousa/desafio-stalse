from __future__ import annotations

from typing import Literal

from sqlalchemy import func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ticket import Ticket


SortField = Literal["id", "created_at", "priority", "status", "customer_name", "channel"]


class TicketDAO:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        """Get a single ticket by ID."""
        return await self.session.get(Ticket, ticket_id)

    async def list_all(self, query_filter: str | None = None) -> list[Ticket]:
        """List tickets with optional text filtering."""
        stmt = select(Ticket).order_by(Ticket.id.asc())

        if query_filter:
            like = f"%{query_filter.strip()}%"
            stmt = stmt.where(
                or_(
                    Ticket.customer_name.ilike(like),
                    Ticket.subject.ilike(like),
                    Ticket.channel.ilike(like),
                    Ticket.status.ilike(like),
                    Ticket.priority.ilike(like)
                )
            )

        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    def _apply_filters(
        self,
        stmt,
        *,
        q: str | None,
        status: str | None,
        priority: str | None,
        channel: str | None,
    ):
        if q:
            like = f"%{q.strip()}%"
            stmt = stmt.where(
                or_(
                    Ticket.customer_name.ilike(like),
                    Ticket.subject.ilike(like),
                    Ticket.channel.ilike(like),
                    Ticket.status.ilike(like),
                    Ticket.priority.ilike(like)
                )
            )
        if status:
            stmt = stmt.where(Ticket.status == status)
        if priority:
            stmt = stmt.where(Ticket.priority == priority)
        if channel:
            stmt = stmt.where(Ticket.channel == channel)
        return stmt

    def _apply_ordering(self, stmt, *, sort: SortField, order: str):
        sort_map = {
            "id": Ticket.id,
            "created_at": Ticket.created_at,
            "priority": Ticket.priority,
            "status": Ticket.status,
            "customer_name": Ticket.customer_name,
            "channel": Ticket.channel,
        }
        col = sort_map[sort]
        return stmt.order_by(col.asc() if order.lower() == "asc" else col.desc())

    async def list_paginated(
        self,
        *,
        q: str | None = None,
        status: str | None = None,
        priority: str | None = None,
        channel: str | None = None,
        limit: int = 20,
        offset: int = 0,
        sort: SortField = "created_at",
        order: str = "desc",
    ) -> tuple[list[Ticket], int]:
        """
        Paginated list (items + total), ready for front.
        """
        base = select(Ticket)
        base = self._apply_filters(base, q=q, status=status, priority=priority, channel=channel)

        count_stmt = select(func.count()).select_from(base.subquery())
        total_res = await self.session.execute(count_stmt)
        total = int(total_res.scalar_one())

        page_stmt = self._apply_ordering(base, sort=sort, order=order).limit(limit).offset(offset)
        result = await self.session.execute(page_stmt)
        items = list(result.scalars().all())

        return items, total

    async def commit(self):
        await self.session.commit()

    async def refresh(self, obj: object):
        await self.session.refresh(obj)