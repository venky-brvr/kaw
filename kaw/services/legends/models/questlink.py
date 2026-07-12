from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel

from kaw.models.collect_user_quest_model import UserQuest


class QuestlinkDifficulty(str, Enum):
    HARD = "hard"
    MEDIUM = "medium"
    EASY = "easy"
    UNKNOWN = "unknown"


class QuestlinkDifficultyIterator:

    _order = {
        QuestlinkDifficulty.HARD: QuestlinkDifficulty.MEDIUM,
        QuestlinkDifficulty.MEDIUM: QuestlinkDifficulty.EASY,
        QuestlinkDifficulty.EASY: QuestlinkDifficulty.HARD,
    }

    def __init__(self, start: QuestlinkDifficulty):
        self.start = start

    def __iter__(self):
        current = None
        while current != self.start:
            if current is None:
                current = self.start
            yield current
            current = self._order[current]


class Questlink(BaseModel):
    id: int
    game_id: int
    from_quest_id: int
    to_quest_id: int
    cost_type: int
    cost_id: Optional[Any]
    cost: Optional[Any]
    sort_rank: int
    choice_text: str
    reward_items: list[Any]

    def get_difficulty(self) -> QuestlinkDifficulty:
        """Get the difficulty of this questlink.

        Returns:
            The difficulty, if found, else unknown.
        """
        difficulty = self.choice_text.split(" ")[0].strip().upper()
        return QuestlinkDifficulty.__members__.get(
            difficulty,
            QuestlinkDifficulty.UNKNOWN,
        )

    def is_initiated(self, active_quests: dict[int, UserQuest]) -> bool:
        """Check if this questlink has been initiated.

        Does not check if the questlink has been completed.
        """
        for quest in active_quests.values():
            if quest.quest_id == self.to_quest_id:
                return True
        return False

    def is_completed(self, active_quests: dict[int, UserQuest]) -> bool:
        """Check if this questlink is completed and collected."""
        for quest in active_quests.values():
            if quest.quest_id != self.to_quest_id:
                continue
            if quest.completed:
                return True
            return False
        return False
