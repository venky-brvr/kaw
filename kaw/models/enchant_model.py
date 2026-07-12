# ruff: noqa
from typing import List, Optional
from pydantic import BaseModel


class UserItemUpdate(BaseModel):
    id: int
    count: int
    expire_date: Optional[float]
    world: int
    location: int
    last_modified: float


class EnchantModel(BaseModel):
    user_item_updates: List[UserItemUpdate]
    result: int
    description: str
