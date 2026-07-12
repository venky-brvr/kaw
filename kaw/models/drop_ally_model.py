# ruff: noqa
from pydantic import BaseModel


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class SoldObject(BaseModel):
    count: int
    max_count: int
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    total_cost: int


class DropAllyModel(BaseModel):
    bank_account: BankAccount
    refund_amount: int
    sold_object: SoldObject
