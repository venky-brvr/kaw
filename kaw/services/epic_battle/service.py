from typing import Any, Optional

import structlog

from kaw import User
from kaw.services import Service
from kaw.services.epic_battle.factory import EpicBattleManagerFactory, EpicBattleTasks
from kaw.services.epic_battle.managers import Manager, EpicBattleManager
from kaw.services.epic_battle.managers.epic_battle import UnloadModifiers

logger = structlog.get_logger()


def autoload(f: Any):
    """Decorate a function to be executed when the class is initiated."""

    def wrapper(*args, **kwargs):
        return f(*args, **kwargs)

    return wrapper


class EpicBattleService(Service):
    """Epic battle service.

    Attacking, assassinating, scouting and stealing epic battles.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: EpicBattleTasks,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return EpicBattleManagerFactory.create(
            task=task,
            user=user,
        )

    def unload(
        self, user: User, modifiers: Optional[list[UnloadModifiers]] = None
    ) -> None:
        """Unload troops and spies on the epic battle.

        # TODO: Allow unload troops and spies separately; attack only bot etc.

        Args:
            user: The User object to unload.

        Returns:
            None.
        """
        manager = EpicBattleManager(user=user)

        manager.go(modifiers)

    def run_multiple(
        self,
        user: User,
        tasks: list[EpicBattleTasks],
    ) -> None:
        """Run multiple tasks on a pre-initialized user.

        Args:
            user: The User object to execute the tasks on.
            tasks: A list of EpicBattleTasks to run.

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
            manager.go()
