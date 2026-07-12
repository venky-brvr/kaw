from typing import Any, Optional

import structlog

from kaw import User
from kaw.services import Service
from kaw.services.equipment.factory import EquipmentFactory, EquipmentTasks
from kaw.services.equipment.managers import Manager
from kaw.services.equipment.strategy import (
    BaseEnchantStrategy,
    BaseTransmuteStrategy,
    SimpleEnchantStrategy,
    SimpleTransmuteStrategy,
)

logger = structlog.get_logger()


def autoload(f: Any):
    """Decorate a function to be executed when the class is initiated."""

    def wrapper(*args, **kwargs):
        return f(*args, **kwargs)

    return wrapper


class EquipmentService(Service):
    """Epic battle service.

    Attacking, assassinating, scouting and stealing epic battles.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: EquipmentTasks,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return EquipmentFactory.create(
            task=task,
            user=user,
        )

    def enchant(
        self,
        user: User,
        minimum_stat: int,
        strategy: Optional[BaseEnchantStrategy] = None,
    ) -> None:
        """Enchant available equipment.

        Args:
            user: The User object to enchant equipment on.
            minimum_stat: The minimum total stats required for a piece of equipment to be enchanted.
            strategy: The strategy object to use to determine the level that each piece of equipment
                      should be levelled to. If no strategy is provided, the SimpleEnchantStrategy is used.

        Returns:
            None.
        """
        if not strategy:
            strategy = SimpleEnchantStrategy()

        return self.run_multiple(
            user=user,
            tasks=[EquipmentTasks.ENCHANT],
            minimum_stat=minimum_stat,
            strategy=strategy,
        )

    def transmute(
        self,
        user: User,
        minimum_stat: int,
        strategy: Optional[BaseTransmuteStrategy] = None,
    ) -> None:
        """Transmute available equipment to charms.

        Args:
            user: The User object to unload.
            minimum_stat: The minimum total stats required for a piece of equipment to be transmuted.
            strategy: The strategy object to use to determine whether or not a piece of equipment should
                      be transmuted. If no strategy is provided, the SimpleTransmuteStrategy is used.

        Returns:
            None.
        """
        if not strategy:
            strategy = SimpleTransmuteStrategy()

        return self.run_multiple(
            user=user,
            tasks=[EquipmentTasks.TRANSMUTE],
            minimum_stat=minimum_stat,
            strategy=strategy,
        )

    def run_multiple(
        self,
        user: User,
        tasks: list[EquipmentTasks],
        **kwargs,
    ) -> None:
        """Run multiple tasks on a pre-initialized user.

        Args:
            user: The User object to execute the tasks on.
            tasks: A list of Equipment tasks to run.

        Returns:
            None.
        """
        if not tasks or not user:
            return

        for task in tasks:
            manager = self.initialize_manager(
                task=task,
                user=user,
            )
            manager.go(**kwargs)
