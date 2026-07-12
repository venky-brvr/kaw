# ruff: noqa
from pydantic import BaseModel
from typing import List, Optional


class Bonus(BaseModel):
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    plunder: int


class User(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int]
    class_id: int
    combined_stats: int
    guild_id: Optional[int]
    difficulty: int
    guild_name: str
    guild_tag: Optional[str]
    war_id: Optional[int]
    war_state: Optional[int]
    war_state_start: Optional[int]
    event_type: Optional[int]
    event_id: Optional[int]
    event_state: Optional[int]
    event_state_start: Optional[int]
    event_state_end: Optional[int]
    recent_gifts: List[str]


class GetBattleListModel(BaseModel):
    users: List[User]
