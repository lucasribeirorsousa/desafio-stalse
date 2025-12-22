from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field, ConfigDict


TicketStatus = Literal["open", "pending", "closed"]
TicketPriority = Literal["low", "normal", "high"]


class TicketOut(BaseModel):
    """
    Representation of a single ticket.
    Used in GET /tickets and PATCH /tickets/{id}.
    """
    id: int
    customer_name: str
    channel: str
    subject: str
    status: TicketStatus
    priority: TicketPriority

    model_config = ConfigDict(from_attributes=True)


class TicketListOut(BaseModel):
    """
    Paginated response for GET /tickets.
    """
    items: list[TicketOut] = Field(default_factory=list)
    total: int
    limit: int
    offset: int


class TicketUpdate(BaseModel):
    """
    Payload of PATCH /tickets/{id}.
    
    Allows you to change the status and/or priority..
    """
    status: Optional[TicketStatus] = Field(default=None)
    priority: Optional[TicketPriority] = Field(default=None)

    def has_changes(self) -> bool:
        return self.status is not None or self.priority is not None
