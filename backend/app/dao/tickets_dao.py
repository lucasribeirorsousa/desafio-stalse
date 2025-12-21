from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from app.models.ticket import Ticket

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
                )
            )
        
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def commit(self):
        await self.session.commit()

    async def refresh(self, obj: object):
        await self.session.refresh(obj)