from enum import Enum
from typing import Callable, Optional, Type

from kaw import User
from kaw.models.collect_user_quest_model import UserQuest
from kaw.services.legends.managers import (
    CollectLegendManager,
    Manager,
    StartQuestlinkLegendManager,
    StartRecurringLegendManager,
    StartStandardLegendManager,
)
from kaw.services.legends.models import (
    Questline,
)


class LegendTasks(str, Enum):
    COLLECT = "collect"
    START_QUESTLINK = "questlink"
    START_STANDARD = "standard"
    START_RECURRING = "recurring"


class LegendManagerFactory:
    @classmethod
    def create(
        cls,
        task: LegendTasks,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        refetch: Optional[Callable[[User], dict[int, UserQuest]]] = None,
    ) -> Manager:
        """Create a manager.

        Args:
            task: The type of task.
            user: The User object.
            questlines: A dictionary of parsed questline objects from the oauth response.
            active_quests: A dictionary of parsed active quest objects from get_active_user_quests.
            refetch: Optional. A callable to reload the data stored in this manager.

        Returns:
            An instance of the requested legend manager.

        Raises:
            ValueError: Invalid legend task name.
        """
        table: dict[LegendTasks, Type[Manager]] = {
            LegendTasks.COLLECT: CollectLegendManager,
            LegendTasks.START_QUESTLINK: StartQuestlinkLegendManager,
            LegendTasks.START_STANDARD: StartStandardLegendManager,
            LegendTasks.START_RECURRING: StartRecurringLegendManager,
        }
        manager = table.get(task)
        if not manager:
            raise ValueError(f"invalid task: {task}")
        return manager(
            user=user,
            questlines=questlines,
            active_quests=active_quests,
            refetch=refetch,
        )
