# ruff: noqa
from typing import List, Optional
from pydantic import BaseModel, RootModel


class RewardItem(BaseModel):
    reward_inbox_id: int
    reward_type: int
    reward_id: int
    count: int


class RewardInboxResult(BaseModel):
    user_reward_inbox_id: int
    headline: str
    message: str
    expire_date: Optional[float]
    reward_items: List[RewardItem]


class RewardCollection(BaseModel):
    reward_inbox_result: RewardInboxResult
    date_collected: int


class HistoryUserRewardsModel(RootModel[List[RewardCollection]]):
    root: List[RewardCollection]
