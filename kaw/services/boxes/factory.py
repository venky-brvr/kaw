from enum import Enum
from typing import Type

from kaw import User

from kaw.services.boxes.managers import (
    BoxManager,
    Manager,
)


class BoxTask(str, Enum):
    OPEN = "open"


class BoxManagerFactory:
    @classmethod
    def create(
        cls,
        task: BoxTask,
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
        table: dict[BoxTask, Type[Manager]] = {
            BoxTask.OPEN: BoxManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
