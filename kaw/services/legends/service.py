from typing import Any

import structlog

from kaw import User
from kaw.models.collect_user_quest_model import UserQuest
from kaw.services import Service
from kaw.services.legends.factory import LegendManagerFactory, LegendTasks
from kaw.services.legends.managers import Manager, StartQuestlinkLegendManager
from kaw.services.legends.models import (
    Questline,
    Questlines,
    QuestlinkDifficultyIterator,
)

logger = structlog.get_logger()


def autoload(f: Any):
    """Decorate a function to be executed when the class is initiated."""

    def wrapper(*args, **kwargs):
        return f(*args, **kwargs)

    return wrapper


class LegendService(Service):
    """Service for legends.

    Interface to view, start and collect legends.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: LegendTasks,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[str, UserQuest],
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return LegendManagerFactory.create(
            task=task,
            user=user,
            questlines=questlines,
            active_quests=active_quests,
            refetch=self.get_active_user_quests,
        )

    def start_legends(self, user: User) -> None:
        """Start standard, recurring and questlink legends.

        Args:
            user: The User object to start legends on.

        Returns:
            None.
        """
        return self.run_multiple(
            user=user,
            tasks=[
                LegendTasks.START_STANDARD,
                LegendTasks.START_RECURRING,
                LegendTasks.START_QUESTLINK,
            ],
        )

    def start_standard_legends(self, user: User) -> None:
        """Start standard legends.

        Args:
            user: The User object to start legends on.

        Returns:
            None.
        """
        return self.run_multiple(
            user=user,
            tasks=[
                LegendTasks.START_STANDARD,
            ],
        )

    def start_questlink_legends(
        self,
        user: User,
        difficulty_iterator: QuestlinkDifficultyIterator,
    ) -> None:
        """Start questlink legends.

        This includes the E/M/H side legend.

        Args:
            user: The User object to start legends on.
            difficulty_iterator: The difficulty selector.

        Returns:
            None.
        """
        active_quests = self.get_active_user_quests(user)

        manager = StartQuestlinkLegendManager(
            user=user,
            questlines=Questlines(**user.data.questlines).root,
            active_quests=active_quests,
            selection=difficulty_iterator,
        )
        manager.go()

    def start_recurring_legends(self, user: User) -> None:
        """Start recurring legends.

        Args:
            user: The User object to start legends on.

        Returns:
            None.
        """
        return self.run_multiple(
            user=user,
            tasks=[
                LegendTasks.START_RECURRING,
            ],
        )

    def collect_legends(self, user: User) -> None:
        """Collect standard, recurring and questlink legends.

        Args:
            user: The User object to collect legends on.

        Returns:
            None.
        """
        return self.run_multiple(
            user=user,
            tasks=[LegendTasks.COLLECT],
        )

    def run_multiple(
        self,
        user: User,
        tasks: list[LegendTasks],
    ) -> None:
        """Run multiple tasks.

        Args:
            user: The User object to execute the tasks on.
            tasks: A list of LegendTasks to run.

        Returns:
            None.
        """
        if not tasks or not user:
            return

        active_quests = self.get_active_user_quests(user)

        for task in tasks:
            manager = self.initialize_manager(
                task=task,
                user=user,
                questlines=Questlines(**user.data.questlines).root,
                active_quests=active_quests,
            )
            manager.go()

    @autoload
    def get_active_user_quests(self, user: User) -> dict[str, UserQuest]:
        """Fetch the users active quests.

        # TODO: Call get_useR_quest_history always at same time as this.

        Returns:
            The active quests for the current user.
        """
        logger.info(event="Fetching active user quests.")
        active_quests = user.get_active_user_quests()
        return active_quests.root
