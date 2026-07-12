import time
from typing import Type

import structlog

from kaw import User
from kaw.models.collect_user_quest_model import UserQuest
from kaw.services.legends.managers import Manager
from kaw.services.legends.models import (
    Quest,
    Questline,
    QuestlineProgressesModel,
)
from kaw.services.legends.parsers import GenericParser, Parser

logger = structlog.get_logger()


class LegendProgressManager(Manager):
    def __init__(
        self,
        user: User,
        questlines: dict[int, Questline],
        active_quests: dict[int, UserQuest],
        parser: Type[Parser] = GenericParser,
    ):
        super().__init__(user, questlines, active_quests, parser)

    def get_active_quest_progresses(self):
        """Get the current legend progress.

        Returns:
            List of dictionaries that has the following structure:

            [
                {
                    "quest_id": int,
                    "questline_id": int,
                    "summary": str,
                    "completed": bool,
                    "tasks": [
                        {
                            "summary": str,
                            "completed": bool,
                            "progress_goal": int,
                            "progress_amount": int,
                        },
                    ],
                    "rewards": [
                        {
                            "id": int,
                            "quest_id": int,
                            "category": int,
                            "item_type": int,
                            "item_id": int,
                            "item_count": int,
                        },
                    ],
                }
            ]

        This is intended to be used by clients to display visualizations
        of an accounts legend progress.
        """

        def _prepare_tasks(quest_data: UserQuest, quest: Quest):
            return [
                {
                    "summary": task.summary,
                    "completed": task_data.progress_amount >= int(task.progress_goal),
                    "progress_goal": task.progress_goal,
                    "progress_amount": task_data.progress_amount,
                }
                for task_data in quest_data.user_quest_tasks.values()
                for task in [quest.get_task(task_data.task_id)]
                if task
            ]

        def _prepare_entry(quest_data: UserQuest):
            if quest_data.questline_id not in self.questlines:
                return {}

            questline = self.questlines[quest_data.questline_id]
            quest = questline.get_quest(quest_data.quest_id)

            if not quest:
                raise KeyError("invalid quest_id.")

            return {
                "quest_id": quest_data.quest_id,
                "questline_id": quest_data.questline_id,
                "summary": quest.summary,
                "completed": quest_data.completed,
                "tasks": _prepare_tasks(quest_data, quest),
                "rewards": quest.rewards or [],
            }

        self.log(details="Compiling legend progress.")

        return [
            entry
            for quest_data in self.active_quests.values()
            if (entry := _prepare_entry(quest_data))
        ]

    def get_questline_progresses(self) -> QuestlineProgressesModel:
        """Return a dataset containing progress within current events questlines.

        Returns:
            List of dictionaries.

            [
                {
                    "questline_id": int,
                    "initiated": bool,
                    "summary": str,
                    "requirements": None | list[dict],
                    "end_date": int,
                    "quests": [
                        {
                            "quest_id": int,
                            "summary": str,
                            "active": bool,
                            "completed": bool,
                            "tasks": [
                                {
                                    "summary": str,
                                    "completed": bool,
                                    "progress_goal": int,
                                    "progress_amount": int,
                                },
                            ],
                        }
                    ]
                }
            ]
        """

        # TODO Add something indicating that collection is required (ie complete, not collected) - no collect_date by progress_amount > required.
        def _get_active_quest_with_id(quest_id: int) -> UserQuest | None:
            active_quest = None
            for quest in self.active_quests.values():
                if quest.quest_id == quest_id:
                    if not active_quest:
                        active_quest = quest
                    else:
                        active_quest = (
                            quest if quest.id > active_quest.id else active_quest
                        )
            return active_quest

        def _has_questline_been_initiated_in_current_period(questline_id: int) -> bool:
            """Return if the questline is currently active.

            If the questline is recurring, checks the current period.
            """
            for quest in self.active_quests.values():
                if quest.questline_id == questline_id and quest.end_date > time.time():
                    return True
            return False

        progresses = []

        for questline in self.questlines.values():
            entry = {
                "questline_id": questline.id,
                "initiated": _has_questline_been_initiated_in_current_period(
                    questline.id,
                ),
                "summary": questline.get_summary(),
                "requirements": questline.requirements_json,
                "end_date": (
                    questline.period_end_date
                    if questline.period_end_date
                    else questline.end_date
                ),
                "quests": [],
            }

            for quest in questline.quests.values():
                # Fetch the latest active quest for this quest ID.
                active_quest = _get_active_quest_with_id(quest.id)
                quest_entry = {
                    "quest_id": quest.id,
                    "details": quest.details,
                    "summary": quest.summary,
                    "rewards": [
                        {"item_id": reward.item_id, "item_count": reward.item_count}
                        for reward in quest.rewards
                    ],
                    "collect_date": active_quest and active_quest.collect_date,
                    "end_date": active_quest and active_quest.end_date,
                    "active": bool(
                        active_quest and active_quest.end_date > time.time(),
                    ),
                    "completed": (active_quest.completed if active_quest else False),
                    "tasks": [],
                }
                for task in quest.tasks.values():
                    task_data = (
                        active_quest.user_quest_tasks.get(task.id)
                        if active_quest
                        else None
                    )
                    quest_entry["tasks"].append(
                        {
                            "summary": task.summary,
                            "optional": task.optional,
                            "completed": (
                                task_data.progress_amount >= task.progress_goal
                                if task_data
                                else None
                            ),
                            "progress_amount": (
                                task_data.progress_amount if task_data else None
                            ),
                            "progress_goal": task.progress_goal,
                        },
                    )
                entry["quests"].append(quest_entry)
            progresses.append(entry)

        return QuestlineProgressesModel(root=progresses)

    def go(self) -> None:
        """Dummy."""
        return
