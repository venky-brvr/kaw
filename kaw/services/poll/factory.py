from enum import Enum
from typing import Type

from kaw import User

from kaw.services.poll.managers import (
    Manager,
    WorldChatManager,
)


class PollTask(str, Enum):
    WORLD_CHAT = "world"


class PollManagerFactory:
    @classmethod
    def create(
        cls,
        task: PollTask,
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
        table: dict[PollTask, Type[Manager]] = {
            PollTask.WORLD_CHAT: WorldChatManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
