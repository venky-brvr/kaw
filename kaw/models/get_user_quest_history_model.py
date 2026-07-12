# ruff: noqa
from pydantic import BaseModel, RootModel
from typing import Iterator, List, Optional, Any


class Reward(BaseModel):
    id: int
    quest_id: int
    category: int
    item_type: int
    item_id: int
    item_count: int


class SelectedQuestLink(BaseModel):
    id: int
    game_id: int
    from_quest_id: int
    to_quest_id: int
    cost_type: int
    cost_id: Optional[Any]
    cost: Optional[Any]
    sort_rank: int
    choice_text: str
    reward_items: List[Any]


class UserQuestHistory(BaseModel):
    id: int
    collect_date: int
    completed: bool
    selected_questlink: Optional[SelectedQuestLink]
    quest_category: int
    quest_asset_id: int
    summary: str
    rewards: List[Reward]


class GetUserQuestHistoryModel(RootModel[List[UserQuestHistory]]):
    root: List[UserQuestHistory]

    def as_list(self) -> List[UserQuestHistory]:
        return self.root
