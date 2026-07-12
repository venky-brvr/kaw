from typing import Any, Callable, Optional, Type

import structlog
from pydantic import BaseModel

from kaw import User
from kaw.models.collect_user_quest_model import UserQuest
from kaw.services.legends.managers import Manager
from kaw.services.legends.models import (
    Quest,
    Questline,
    Questlink,
    QuestlinkDifficulty,
    QuestlinkDifficultyIterator,
)
from kaw.services.legends.parsers import (
    Parser,
    QuestlinkLegendParser,
    RecurringLegendParser,
    StandardLegendParser,
)

logger = structlog.get_logger()


QUESTLINK_SELECTION_REQUIRED = {
    "completed": False,
    "collect_date": None,
    "selected_questlink_id": None,
}


def model_has_values(model: BaseModel, values: dict[str, Any]):
    for key, value in values.items():
        if getattr(model, key) != value:
            return False
    return True


class _BaseStartLegendManager(Manager):
    def available_questlines(self) -> list[Questline]:
        """Find questlines that are ready to initiate.

        This is a reconstruction of the `availableQuestlines()` method
        from the source code of the KaW application found at:

        sources/ata/squid/core/models/quest/QuestData.java

        This method is used by the app to determine what questlines should
        be started. It handles all questline types.

        The logic is as follows:

        1. Constructs a set of questlines whose *current* iteration has
           been initiated by the account. The *current* iteration of a
           questline is the most recent period, which is either 1 period spanning
           the length of the event for static questlines like the main event or
           the E/M/H side legend, or the current days periods, usually 1 day in length, for
           the side legends that get reinitiated daily.
        2. For each questline, checks if its active and its requirements are met.
        3. Checks if it's in the set constructed in 1, which determines if its already
           been initiated in this period.
        """
        # Set of questlines whose current period has been initiated by the account.
        active_current_questlines = set()

        for active_quest in self.active_quests.values():
            # self.questlines is filtered through the subclasses
            # 'parser', so it's not guaranteed that all questlines
            # will be present in self.questlines.
            questline = self.questlines.get(active_quest.questline_id)
            if not questline:
                continue
            current_iteration = questline.current_iteration_number()
            if current_iteration is None:
                continue
            if active_quest.iteration == current_iteration:
                active_current_questlines.add(questline.id)

        def available(questline: Questline):
            if not questline.is_active():
                self.log(
                    details=f"Questline: {questline.id} is not active.",
                    questline_id=questline.id,
                    start_date=questline.start_date,
                    end_date=questline.end_date,
                )
                return False

            if not questline.is_requirements_met(self.user.data):
                self.log(
                    details=f"Questline: {questline.id} requirements not met.",
                    questline=questline.id,
                    requirements=questline.requirements_json,
                )
                return False

            if questline.id in active_current_questlines:
                self.log(
                    details=f"Questline: {questline.id} has already been initiated.",
                    questline=questline.id,
                )
                return False

            return True

        return list(filter(available, self.questlines.values()))


class StartQuestlinkLegendManager(_BaseStartLegendManager):
    """Handle starting questlink legends.

    # TODO: These should not be optional. DI.
    """

    def __init__(
        self,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        parser: Type[Parser] = QuestlinkLegendParser,
        refetch: Optional[Callable[[], dict[int, UserQuest]]] = None,
        selection: QuestlinkDifficultyIterator = QuestlinkDifficultyIterator(
            QuestlinkDifficulty.HARD,
        ),
    ):
        super().__init__(user, questlines, active_quests, parser, refetch)
        self.selection = selection

    def get_next_questlink(self, quest: Quest) -> Questlink | None:
        """Get the next uninitiated questlink."""
        for selection in self.selection:
            questlink = quest.get_questlink_by_difficulty(selection)
            if not questlink:
                return None
            if not questlink.is_initiated(self.active_quests):
                return questlink
        return None

    def initiate_questlines(self, questlines: dict[int, Questline]):
        """Initiate the questlink questlines."""
        for questline in self.available_questlines():
            if not questline.contains_questlink_quests():
                raise ValueError("no questlinks.")
            self.start_questline(questline.id)

    def initiate_questlinks(self, quest: Quest) -> None:
        """Initiate a new questlink if needed.

        Decides if a new questlink needs to be initiated, and initiates
        it if needed. Uses the order determines by "selection".

        Args:
            quest: The quest with questlinks.
        """
        for active_quest in self.active_quests.values():
            if quest.id != active_quest.quest_id:
                continue
            if not model_has_values(active_quest, QUESTLINK_SELECTION_REQUIRED):
                continue
            questlink = self.get_next_questlink(quest)
            if not questlink:
                raise ValueError(
                    "Questlink conflict ocurred. A questlink selection needed to "
                    "be made, but no questlink difficulty was available.",
                )
            difficulty = questlink.get_difficulty()
            self.log(
                f"Starting the {difficulty.value} difficulty questlink.",
                difficulty=difficulty.value,
            )
            self.select_questlink(questlink.id, active_quest.id)

    def get_questlink_quests(
        self,
        questlines: dict[int, Questline],
    ) -> list[Quest] | None:
        quests = []

        for questline in questlines.values():
            for quest in questline.quests.values():
                if quest.has_questlinks():
                    quests.append(quest)

        return quests

    def go(self) -> None:
        """Start questlink legends."""
        self.log(details="Checking for questlink questlines to start.")

        # First, initiate the questline(s) if neccessary.
        self.initiate_questlines(self.questlines)

        # Fetch the "master" quests that have questlinks.
        questlink_quests = self.get_questlink_quests(self.questlines)

        # Next, check if a questlink needs to be selected.
        for quest in questlink_quests:
            self.initiate_questlinks(quest)
            self.sleep_random()


class StartStandardLegendManager(_BaseStartLegendManager):
    def __init__(
        self,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        parser: Type[Parser] = StandardLegendParser,
        refetch: Optional[Callable[[], dict[int, UserQuest]]] = None,
    ):
        super().__init__(user, questlines, active_quests, parser, refetch)

    def initiate_questlines(self):
        """Initiate standard questlines."""
        for questline in self.available_questlines():
            self.start_questline(questline.id)
            self.sleep_random()

    def go(self) -> None:
        """Start standard legends."""
        self.log("Checking for standard questlines to start.")

        self.initiate_questlines()


class StartRecurringLegendManager(_BaseStartLegendManager):
    def __init__(
        self,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        parser: Type[Parser] = RecurringLegendParser,
        refetch: Optional[Callable[[], dict[int, UserQuest]]] = None,
    ):
        super().__init__(user, questlines, active_quests, parser, refetch)

    def initiate_questlines(self, questlines: dict[int, Questline]):
        """Initiate recurring questlines.

        Args:
            questlines: All recurring questlines.
        """
        for questline in self.available_questlines():
            self.start_questline(questline.id)
            self.sleep_random()

    def go(self) -> None:
        """Start recurring legends."""
        self.log("Checking for recurring questlines to start.")

        self.initiate_questlines(self.questlines)
