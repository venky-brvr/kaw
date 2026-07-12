# ruff: noqa
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class PurchasedObject(BaseModel):
    world: int
    location: int
    id: int
    level: int
    unit_count: int


class UserItemUpdate(BaseModel):
    id: int
    count: int
    expire_date: Optional[Any]
    world: int
    location: int
    last_modified: float


class UpgradeBuildingModel(BaseModel):
    bank_account: Optional[Any]
    purchased_object: PurchasedObject
    user_achievements: Optional[Any]
    user_item_updates: List[UserItemUpdate]
    user_tasks: Dict[str, int]
    purchased_count: int
    user_buildings: Optional[Any]
    user_buy_item_counts: Optional[Any]
