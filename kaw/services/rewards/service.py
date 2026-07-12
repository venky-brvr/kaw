from typing import Any

import structlog

from kaw import User
from kaw.services import Service
from kaw.services.rewards.factory import InboxManagerFactory, InboxTasks
from kaw.services.rewards.managers import Manager

logger = structlog.get_logger()


def autoload(f: Any):
    """Decorate a function to be executed when the class is initiated."""

    def wrapper(*args, **kwargs):
        return f(*args, **kwargs)

    return wrapper


class InboxRewardsService(Service):
    """Epic battle service.

    Attacking, assassinating, scouting and stealing epic battles.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: InboxTasks,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return InboxManagerFactory.create(
            task=task,
            user=user,
        )

    def collect_inbox_rewards(
        self,
        user: User,
    ) -> None:
        """Collect available inbox rewards..

        Args:
            user: The User to collect rewards for.

        Returns:
            None.
        """
        return self.run_multiple(
            user=user,
            tasks=[InboxTasks.COLLECT],
        )

    def run_multiple(
        self,
        user: User,
        tasks: list[InboxTasks],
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
