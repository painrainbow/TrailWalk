import uuid
from datetime import datetime, date
from typing import Optional

from sqlalchemy import String, Integer, Numeric, Date, Boolean, ForeignKey, func, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class DailyLog(Base):
    __tablename__ = "daily_logs"
    __table_args__ = (
        UniqueConstraint("character_id", "log_date", name="uq_character_log_date"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    character_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("characters.id"), nullable=False
    )
    log_date: Mapped[date] = mapped_column(Date, nullable=False)
    
    steps: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    calories_in: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    calories_out: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    exercises: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    
    pages_read: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    finished_book: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    book_total_pages: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    
    daily_limit_penalty_m: Mapped[float] = mapped_column(
        Numeric, nullable=False, default=0
    )
    distance_walked_today_m: Mapped[float] = mapped_column(
        Numeric, nullable=False, default=0
    )
    
    created_at: Mapped[datetime] = mapped_column(
        server_default=func.now(), nullable=False
    )

    # Связи
    character: Mapped["Character"] = relationship(back_populates="daily_logs")