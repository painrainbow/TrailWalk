from sqlalchemy import String, Numeric, Integer
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class MapNode(Base):
    __tablename__ = "map_nodes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    position_m: Mapped[float] = mapped_column(Numeric, nullable=False, index=True)
    type: Mapped[str] = mapped_column(String, nullable=False)
    title: Mapped[str] = mapped_column(String, nullable=False)
    description: Mapped[str] = mapped_column(String, nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)