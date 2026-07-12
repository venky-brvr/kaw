from enum import Enum
from typing import Type

from kaw import User
from kaw.services.rewards.managers import (
    InboxCollectionManager,
    Manager,
)


class InboxTasks(str, Enum):
    COLLECT = "collect"


class InboxManagerFactory:
    @classmethod
    def create(
        cls,
        task: InboxTasks,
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
        table: dict[InboxTasks, Type[Manager]] = {
            InboxTasks.COLLECT: InboxCollectionManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
