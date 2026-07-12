from typing import Callable, Optional, Type

import structlog

from kaw import User
from kaw.models.collect_user_quest_model import UserQuest
from kaw.services.legends.managers.manager import Manager
from kaw.services.legends.models import (
    Quest,
    Questline,
)
from kaw.services.legends.parsers import CollectLegendParser, Parser

logger = structlog.get_logger()


class _BaseCollectLegendManager(Manager):
    def _is_quest_not_collected(
        self,
        _: Quest,
        active_quest: UserQuest,
    ) -> bool:
        """Check if a quest has not already been collected.

        Args:
            quest: The quest object to check.
            active_quest: The corresponding active_user_quest entry for this quest.

        Returns:
            True if the quest has not been collected, False otherwise.
        """
        return not (active_quest.completed and active_quest.collect_date)

    def _is_tasks_completed(
        self,
        quest: Quest,
        active_quest: UserQuest,
    ) -> bool:
        """Check if all tasks are completed for a quest.

        Tasks are either required or not required.

        All required tasks must be completed.

        Minimum number of tasks, given by min_tasks_completed, must be completed.
        """
        # Number of quests completed.
        completed = 0

        for task_data in active_quest.user_quest_tasks.values():
            task = quest.get_task(task_data.task_id)
            if not task:
                continue
            if task.is_completed(task_data.progress_amount):
                completed += 1
            else:
                self.log(
                    details=f"Incomplete Task: {task.summary}.",
                    quest_id=active_quest.quest_id,
                    progress=task_data.progress_amount,
                )
                if not task.optional:
                    return False

        if completed >= quest.min_tasks_completed:
            self.log(
                details=f"Quest: {quest.summary} all tasks completed.",
                quest_id=quest.id,
            )
            return True

        return False

    def can_quest_be_collected(
        self,
        quest: Quest,
        active_quest: UserQuest,
    ) -> bool:
        """Check if a quest can be collected.

        This considers two criteria:
        - The quest must not already be collected.
        - All tasks must be completed for the quest.

        Args:
            quest:
            active_quest:

        Returns:
            bool: True if the quest can be collected, False otherwise.
        """
        conditions = [
            self._is_quest_not_collected,
            self._is_tasks_completed,
        ]
        return all(condition(quest, active_quest) for condition in conditions)


class CollectLegendManager(_BaseCollectLegendManager):
    """Lazily collect legends.

    Collects legends when completed.
    """

    def __init__(
        self,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        parser: Optional[Type[Parser]] = CollectLegendParser,
        refetch: Optional[Callable[[], dict[int, UserQuest]]] = None,
    ) -> None:
        super().__init__(user, questlines, active_quests, parser, refetch)

    def go(self) -> None:
        """Run the CollectLegendManager."""
        self.log(details="Checking for legends that can be collected.")

        for active_quest in self.active_quests.values():
            if active_quest.questline_id not in self.questlines:
                self.log(
                    details="Questline no longer available.",
                    questline=active_quest.questline_id,
                )
                continue

            questline = self.questlines[active_quest.questline_id]
            quest = questline.get_quest(active_quest.quest_id)

            if not self.can_quest_be_collected(quest, active_quest):
                continue

            self.collect_quest(
                quest_id=active_quest.quest_id,
                user_quest_id=active_quest.id,
            )
