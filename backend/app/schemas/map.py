from __future__ import annotations
from typing import Optional, Any
from pydantic import BaseModel

class NodeMapInfo(BaseModel):
    id: int
    position_m: float
    type: str
    title: str

class MapResponse(BaseModel):
    total_distance_m: float
    nodes: list[NodeMapInfo]

class NodeChoiceResponse(BaseModel):
    id: str
    label: str
    requirement: Optional[dict] = None
    available: bool
    current_value: int

class NodeDetailResponse(BaseModel):
    id: int
    position_m: float
    type: str
    title: str
    description: str
    choices: list[NodeChoiceResponse]
    fallback: Optional[dict] = None
    can_reach: bool
    distance_needed_m: float
    remaining_today_m: float

class CompleteNodeRequest(BaseModel):
    choice_id: str