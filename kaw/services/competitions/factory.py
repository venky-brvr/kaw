from enum import Enum
from typing import Type

from kaw import User
from kaw.services.competitions.managers import (
    CollectCompetitionManager,
    Manager,
)


class CompetitionTask(str, Enum):
    COLLECT = "collect"


class CompetitionManagerFactory:
    @classmethod
    def create(
        cls,
        task: CompetitionTask,
        user: User,
    ) -> Manager:
        """Create a manager.

        Args:
            task: The type of task.
            user: The User object.

        Returns:
            An instance of the requested inbox manager.

        Raises:
            ValueError: Invalid task name.
        """
        table: dict[CompetitionTask, Type[Manager]] = {
            CompetitionTask.COLLECT: CollectCompetitionManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
