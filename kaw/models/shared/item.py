# ruff: noqa
from typing import Any, Optional, List

from pydantic import BaseModel


class Restriction(BaseModel):
    world: int
    location: int
    location_group: Optional[Any] = None


class Item(BaseModel):
    id: int
    level: Optional[Any] = None
    level_track_id: Optional[Any] = None
    game_id: int
    name: str
    description: str
    type: int
    sort_type: int
    cost: int
    points_cost: int
    conversion_map: Optional[Any] = None
    max_count: int
    active: bool
    active_start_date: Optional[Any] = None
    active_end_date: Optional[Any] = None
    activate_count: Optional[Any] = None
    lifetime: Optional[Any] = None
    gift: bool
    sort_date: int
    restriction_groups: List[Any]
    max_active_count: Optional[Any] = None
    base_id: Optional[Any] = None
    base_max_count: Optional[Any] = None
    restrictions: List[Restriction]
    attack: int
    defense: int
    plunder: int
    net_worth: int
    percentage: int
    spy_attack: int
    pve_plunder: Optional[int] = None
    reward_cost: Optional[int] = None
    spy_defense: int
    buy_item_disabled: Optional[bool] = None
    sell_item_disabled: Optional[bool] = None
    unlock_achievement_id: Optional[int] = None
    unlock_achievement_level: Optional[int] = None
