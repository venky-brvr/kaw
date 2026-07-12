# ruff: noqa
from pydantic import BaseModel
from typing import Optional, Any


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class PurchasedObject(BaseModel):
    count: int
    max_count: int
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    total_cost: int


class PurchaseAllyModel(BaseModel):
    bank_account: Optional[BankAccount] = None
    purchased_object: Optional[PurchasedObject] = None
    user_achievements: Optional[Any] = None
    user_item_updates: Optional[Any] = None
    user_tasks: Optional[Any] = None
    purchased_count: Optional[int] = None
    user_buildings: Optional[Any] = None
    user_buy_item_counts: Optional[Any] = None
