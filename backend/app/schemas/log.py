from __future__ import annotations
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field

class DailyLogCreate(BaseModel):
    steps: int = Field(default=0, ge=0)
    calories_in: int = Field(default=0, ge=0)
    calories_out: int = Field(default=0, ge=0)
    exercises: dict[str, int] = Field(default_factory=dict)
    pages_read: int = Field(default=0, ge=0)
    finished_book: bool = False
    book_total_pages: int = Field(default=0, ge=0)
    # Добавлено поле для выбора режима силы
    strength_mode: Optional[str] = None 

class DailyLogResponse(BaseModel):
    log_date: date
    gained_xp: dict[str, int]
    levels: dict[str, int]
    today: dict