from enum import Enum
from typing import Type

from kaw import User
from kaw.services.kingdom.managers import (
    Manager,
)
from kaw.services.kingdom.managers.building import BuildingManager


class KingdomTask(str, Enum):
    BUILDINGS = "buildings"


class KingdomManagerFactory:
    @classmethod
    def create(
        cls,
        task: KingdomTask,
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
        table: dict[KingdomTask, Type[Manager]] = {
            KingdomTask.BUILDINGS: BuildingManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
