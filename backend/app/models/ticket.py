from __future__ import annotations

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.config.database import Base


class Ticket(Base):
    """
    Ticket model.

    Defined fields:
    created_at, customer_name, channel, subject, status, priority.
    """
    __tablename__ = "tickets"

    id: Mapped[int] = mapped_column(
        Integer, 
        primary_key=True, 
        index=True
    )
    customer_name: Mapped[str] = mapped_column(
        String(120), 
        nullable=False
    )
    channel: Mapped[str] = mapped_column(
        String(30), 
        nullable=False
    )
    subject: Mapped[str] = mapped_column(
        String(255), 
        nullable=False
    )
    status: Mapped[str] = mapped_column(
        String(20), 
        nullable=False, 
        default="open", 
        index=True
    )
    priority: Mapped[str] = mapped_column(
        String(20), 
        nullable=False, 
        default="normal", 
        index=True
    )
    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
