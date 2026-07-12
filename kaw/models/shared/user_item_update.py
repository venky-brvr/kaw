# ruff: noqa
from pydantic import BaseModel
from typing import Any, Optional

from .item import Item


class UserItemUpdate(BaseModel):
    game_id: int
    user_id: int
    item: Item
    level: int
    count: int
    world: int
    location: int
    expire_date: Optional[Any] = None
    last_modified: Optional[int] = None
