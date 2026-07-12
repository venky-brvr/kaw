from enum import Enum
from typing import Type

from kaw import User
from kaw.services.epic_battle.managers import (
    EpicBattleManager,
    Manager,
)


class EpicBattleTasks(str, Enum):
    UNLOAD = "unload"


class EpicBattleManagerFactory:
    @classmethod
    def create(
        cls,
        task: EpicBattleTasks,
        user: User,
    ) -> Manager:
        """Create a manager.

        Args:
            task: The type of task.
            user: The User object.

        Returns:
            An instance of the requested epic battle manager.

        Raises:
            ValueError: Invalid task name.
        """
        table: dict[EpicBattleTasks, Type[Manager]] = {
            EpicBattleTasks.UNLOAD: EpicBattleManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
