from enum import Enum
from typing import Type

from kaw import User
from kaw.services.equipment.managers import (
    EnchantManager,
    Manager,
    TransmuteManager,
)


class EquipmentTasks(str, Enum):
    ENCHANT = "enchant"
    TRANSMUTE = "transmute"


class EquipmentFactory:
    @classmethod
    def create(
        cls,
        task: EquipmentTasks,
        user: User,
    ) -> Manager:
        """Create a manager.

        Args:
            task: The type of task.
            user: The User object.

        Returns:
            An instance of the requested equipment manager.

        Raises:
            ValueError: Invalid task name.
        """
        table: dict[EquipmentTasks, Type[Manager]] = {
            EquipmentTasks.ENCHANT: EnchantManager,
            EquipmentTasks.TRANSMUTE: TransmuteManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
        )
