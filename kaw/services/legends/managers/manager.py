import random
import time
from abc import ABC, abstractmethod
from typing import Any, Callable, Optional, Type

import structlog

from kaw import User
from kaw.models import CollectUserQuestModel, StartQuestlineModel
from kaw.models.collect_user_quest_model import UserQuest
from kaw.services.legends.models import Questline
from kaw.services.legends.parsers import Parser

logger = structlog.get_logger()


class Manager(ABC):
    def __init__(
        self,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        parser: Type[Parser] = Parser,
        refetch: Optional[Callable[[User], dict[int, UserQuest]]] = None,
    ):
        self.user = user
        self.active_quests = active_quests
        self.parser = parser
        self.refetch = refetch
        self.questlines = self.filter(questlines)

    def filter(self, questlines: dict[int, Questline]) -> dict[int, Questline]:
        return self.parser.parse(questlines)

    def log(self, details: str, **kwargs: Any) -> None:
        """Emit a log message.

        Args:
            details: The details of the event.
            kwargs: Additional key/value pairs to include in the log message.
        """
        logger.info(
            event=details,
            email=self.user.email,
            username=self.user.data.username,
            **kwargs,
        )

    @abstractmethod
    def go(self) -> None: ...

    def sleep_random(self):
        """Sleep for a random amount of time."""
        time.sleep(
            random.uniform(1.5, 4) if random.random() < 0.9 else random.uniform(5, 10)
        )

    def refresh_active_quests(self) -> None:
        """Reload active user quests."""
        self.log(
            details="Refreshing Active Quests",
        )

        if not self.refetch:
            return
        self.refetch(self.user)

    def start_questline(self, questline_id: int) -> StartQuestlineModel:
        """Start a questline.

        Args:
            questline_id:

        Returns:
            The start_questline model.
        """
        self.log(
            details=f"Starting Questline: {questline_id}",
            questline=questline_id,
        )
        response = self.user.start_questline(questline_id)
        self.refresh_active_quests()
        return response

    def select_questlink(
        self,
        questlink_id: int,
        user_quest_id: int,
    ) -> CollectUserQuestModel:
        """Select a questlink.

        Args:
            questlink_id:
            user_quest_id:

        Returns:
            The CollectUserQuest model.
        """
        self.log(
            details=f"Starting Questlink: {questlink_id}",
            user_quest_id=user_quest_id,
        )
        response = self.user.make_questlink_selection(questlink_id, user_quest_id)
        self.refresh_active_quests()
        return response

    def collect_quest(self, quest_id: int, user_quest_id: int) -> CollectUserQuestModel:
        """Collect a questline.

        Args:
            quest_id: The ID of the Quest.
            user_quest_id: The ID of the User Quest Instance.
        """
        quest = None

        for questline in self.questlines.values():
            if quest := questline.get_quest(quest_id):
                break

        if not quest:
            raise ValueError(f"Unknown Quest with ID: {quest_id}")

        self.log(
            details=f"Collecting Quest: {quest.summary}",
            quest_id=quest_id,
            user_quest_id=user_quest_id,
        )
        collected_quest = self.user.collect_user_quest(quest_id, user_quest_id)
        self.refresh_active_quests()
        return collected_quest

    def set_active_quests(self, active_quests: dict[int, UserQuest]):
        self.active_quests = active_quests

    def set_questlines(self, questlines: dict[int, Questline]) -> None:
        self.questlines = questlines
