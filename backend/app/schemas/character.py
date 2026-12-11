from __future__ import annotations
import uuid
from datetime import date
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field

# --- Входящие данные ---
class CharacterCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=50)
    strength_mode: str = Field(default="calories", pattern="^(calories|exercises)$")

# --- Исходящие данные ---
class TodayStats(BaseModel):
    date: date
    steps: int
    daily_limit_m: float
    daily_limit_penalty_m: float
    effective_limit_m: float
    distance_walked_today_m: float
    remaining_today_m: float
    available_from_steps_m: float

class CharacterResponse(BaseModel):
    id: uuid.UUID
    name: str
    strength_mode: str
    levels: dict[str, int]
    xp: dict[str, int]
    current_node_id: Optional[int]
    distance_walked_m: float
    progress_percent: float
    today: Optional[TodayStats] = None

    model_config = ConfigDict(from_attributes=True)