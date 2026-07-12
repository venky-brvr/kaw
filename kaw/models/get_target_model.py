# ruff: noqa
from typing import List, Optional, Dict, Any

from pydantic import BaseModel


class Meter(BaseModel):
    name: str
    changed: int
    current: int
    max: int
    hint: str
    type: int
    action_type: int
    influence_type: int
    action: Optional[Any]
    item_restrictions: List[Any]
    properties: Optional[Dict[str, Any]]
    layer: int


class Meters(BaseModel):
    health: Meter
    stats: List[Meter]
    progress: List[Meter]


class GetTargetModel(BaseModel):
    name: str
    status: str
    hint: str
    completion_story: str
    active: bool
    next_regen: Optional[int] = None
    meters: Meters
    actions: List[Any]
    health_boundaries: List[int]
