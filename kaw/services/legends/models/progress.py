from pydantic import BaseModel, RootModel


class QuestProgressTaskModel(BaseModel):
    summary: str
    optional: bool
    completed: bool | None
    progress_goal: int
    progress_amount: int | None


class QuestProgressRewardModel(BaseModel):
    item_id: int
    item_count: int


class QuestProgressModel(BaseModel):
    quest_id: int
    details: str
    summary: str
    rewards: list[QuestProgressRewardModel]
    collect_date: float | None
    end_date: float | None
    active: bool
    completed: bool
    tasks: list[QuestProgressTaskModel]


class LegendProgressModel(BaseModel):
    questline_id: int
    initiated: bool
    summary: str
    requirements: str | None
    """A JSON string containing the requirements for the questline."""
    end_date: float
    quests: list[QuestProgressModel]


class QuestlineProgressesModel(RootModel[list[LegendProgressModel]]):
    root: list[LegendProgressModel]
