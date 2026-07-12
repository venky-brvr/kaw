from typing import Any, Optional

from pydantic import BaseModel

from .questlink import Questlink, QuestlinkDifficulty


class QuestReward(BaseModel):
    id: int
    quest_id: int
    category: int
    item_type: int
    item_id: int
    item_count: int


class QuestTask(BaseModel):
    id: int
    quest_id: int
    sort_rank: int
    optional: bool
    initial_source: int
    progress_type: int
    progress_id: int
    progress_goal: int
    progress_parameter_json: Optional[Any]
    summary: str
    details: str

    def is_completed(self, progress_amount: int | str) -> bool:
        progress_amount = int(progress_amount)
        return progress_amount >= self.progress_goal


class Quest(BaseModel):
    id: int
    questline_id: int
    category: int
    sort_rank: int
    asset_id: int
    min_tasks_completed: int
    success_quest_id: Optional[int]
    start_costs: list[dict[Any, Any]]
    collect_costs: list[dict[Any, Any]]
    rewards: list[QuestReward]
    invisible_rewards: list[dict[Any, Any]]
    unrewards: list[dict[Any, Any]]
    summary: str
    details: str
    success_message: str
    failure_message: str
    auto_start: bool
    questlinks: list[Questlink]
    tasks: dict[str, QuestTask]

    def get_task(self, task_id: str | int) -> QuestTask | None:
        return self.tasks.get(str(task_id))

    def get_questlink(self, questlink_id: str | int) -> Questlink | None:
        for questlink in self.questlinks:
            if questlink.id == questlink_id:
                return questlink
        return None

    def get_questlink_by_difficulty(
        self,
        difficulty: QuestlinkDifficulty,
    ) -> Questlink | None:
        for questlink in self.questlinks:
            if questlink.get_difficulty() == difficulty:
                return questlink
        return None

    def has_questlinks(self) -> bool:
        return bool(self.questlinks)
