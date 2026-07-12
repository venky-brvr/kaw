# ruff: noqa
from pydantic import BaseModel, RootModel
from typing import List, Iterator


class Achievement(BaseModel):
    game_id: int
    user_id: int
    achievement_id: int
    level: int
    last_updated: float


class GetAchievementsModel(RootModel[List[Achievement]]):
    root: List[Achievement]

    def as_list(self) -> List[Achievement]:
        return self.root
