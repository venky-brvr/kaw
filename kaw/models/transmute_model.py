# ruff: noqa
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class UserItemUpdate(BaseModel):
    id: int
    count: int
    expire_date: Optional[float] = None
    world: int
    location: int
    last_modified: Optional[float] = None


class TransmuteModel(BaseModel):
    user_item_updates: List[UserItemUpdate]
