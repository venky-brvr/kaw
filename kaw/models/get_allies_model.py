# ruff: noqa
from pydantic import BaseModel, RootModel
from typing import Any, List, Optional


class Bonus(BaseModel):
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    plunder: int


class Ally(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[Any] = None
    class_id: int
    combined_stats: int
    guild_id: Optional[Any] = None
    cost: int
    bonus: Bonus
    recent_gifts: List[Any]


class GetAlliesModel(RootModel[List[Ally]]):
    root: List[Ally]

    def as_list(self) -> List[Ally]:
        return self.root
