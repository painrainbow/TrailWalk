from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import String, Integer, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CharacterNodeProgress(Base):
    __tablename__ = "character_node_progress"

    character_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("characters.id"), primary_key=True
    )
    node_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("map_nodes.id"), primary_key=True
    )
    choice_id: Mapped[str] = mapped_column(String, nullable=False)
    completed_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )

    character: Mapped[Character] = relationship(back_populates="node_progress")