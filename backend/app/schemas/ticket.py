from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional
from pydantic import BaseModel, Field


TicketStatus = Literal["open", "pending", "closed"]
TicketPriority = Literal["low", "normal", "high"]


class TicketOut(BaseModel):
    id: int
    customer_name: str
    channel: str
    subject: str
    status: TicketStatus
    priority: TicketPriority
    created_at: datetime

    model_config = {"from_attributes": True}


class TicketUpdate(BaseModel):
    """
    Payload of PATCH /tickets/{id}.
    
    Allows you to change the status and/or priority..
    """
    status: Optional[TicketStatus] = Field(default=None)
    priority: Optional[TicketPriority] = Field(default=None)

    def has_changes(self) -> bool:
        return self.status is not None or self.priority is not None
