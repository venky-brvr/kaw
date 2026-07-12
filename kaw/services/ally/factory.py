from enum import Enum
from typing import Type

from kaw import User
from kaw.services.ally.managers import HireAllyManager, Manager


class AllyTask(str, Enum):
    HIRE = "hire"


class AllyManagerFactory:
    @classmethod
    def create(
        cls,
        task: AllyTask,
        user: User,
    ) -> Manager:
        """Create a manager.

        Args:
            task: The type of task.
            user: The User object.

        Returns:
            An instance of the requested poll manager.

        Raises:
            ValueError: Invalid task name.
        """
        table: dict[AllyTask, Type[Manager]] = {
            AllyTask.HIRE: HireAllyManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
