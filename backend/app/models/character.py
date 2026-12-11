from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import String, Integer, Numeric, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Character(Base):
    __tablename__ = "characters"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), unique=True, nullable=False
    )
    name: Mapped[str] = mapped_column(String, nullable=False)
    strength_mode: Mapped[str] = mapped_column(
        String, nullable=False, default="calories"
    )
    
    endurance_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    strength_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    intellect_xp: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    current_node_id: Mapped[int | None] = mapped_column(
        Integer, ForeignKey("map_nodes.id"), nullable=True
    )
    distance_walked_m: Mapped[float] = mapped_column(
        Numeric, nullable=False, default=0
    )
    
    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )

    user: Mapped[User] = relationship(back_populates="character")
    daily_logs: Mapped[list[DailyLog]] = relationship(back_populates="character")
    node_progress: Mapped[list[CharacterNodeProgress]] = relationship(back_populates="character")