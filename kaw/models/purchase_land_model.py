# ruff: noqa
from pydantic import BaseModel
from typing import Optional, Dict, Any


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class PurchasedObject(BaseModel):
    land_masks: Dict[int, int]
    next_land_costs: Dict[int, Optional[int]]
    land_list: Optional[Any]
    next_land_cost: Optional[Any]


class PurchaseLandModel(BaseModel):
    bank_account: BankAccount
    purchased_object: PurchasedObject
    user_achievements: Optional[Any]
    user_item_updates: Optional[Any]
    user_tasks: Dict[str, Any]
    purchased_count: int
    user_buildings: Optional[Any]
    user_buy_item_counts: Optional[Any]
