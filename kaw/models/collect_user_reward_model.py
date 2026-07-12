# ruff: noqa
from pydantic import BaseModel

from typing import Any, Optional

from .collect_user_quest_model import Item, UserItem


class SuccessfulDeposit(BaseModel):
    reward_inbox_id: int
    reward_type: int
    reward_id: int
    count: int


class CollectUserRewardModel(BaseModel):
    bank_account: Optional[str]
    user_item_updates: list[UserItem]
    collection_reward_items: list[Any]
    successful_deposits: list[SuccessfulDeposit]
    alert_message: str
