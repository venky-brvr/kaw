"""Questline model."""

import json
import time
from typing import Optional

from pydantic import BaseModel, RootModel

from kaw.structs import UserData

from .quest import Quest
from .questlink import QuestlinkDifficulty


class Questline(BaseModel):
    id: int
    category: int
    sort_rank: int
    requirements_json: Optional[str]
    period_start_date: Optional[int]
    period_end_date: Optional[int]
    next_period_start_date: Optional[int]
    start_date: int
    end_date: int
    duration: Optional[int]
    interval: Optional[int]
    active: bool
    has_essential_questlinks: bool
    version: int
    quests: dict[str, Quest]
    requirements_met: Optional[bool] = None

    def get_summary(self) -> str:
        """Return a summary of this questline."""
        quests = list(self.quests.values())
        if len(quests) == 1:
            return quests[0].summary
        if self.contains_questlink_quests():
            return "Easy/Medium/Hard Side Legend"
        if "collect" in quests[0].summary.lower():
            return "".join(
                filter(lambda x: x.isalpha() or x in (" "), quests[0].summary)
            )
        return "Misc. Side Legend"

    def get_quest(self, quest_id: str | int) -> Quest | None:
        return self.quests.get(str(quest_id))

    def is_active(self) -> bool:
        """Port of the 'periodActive()' method from PeriodicModel.java.

        Determines if a questline is active in the current period.

        Returns:
            True if the period is active, False otherwise.
        """
        now = time.time()

        if self.active is not None and not int(self.active):
            return False

        if self.start_date is None:
            if (self.end_date is None) or (now < self.end_date):
                return True
            return False

        if now < self.start_date:
            return False

        if (self.end_date is not None) and (now >= self.end_date):
            return False
        if self.duration is None:
            return True
        minutes_elapsed = (now - self.start_date) / 60
        if self.interval is None:
            if minutes_elapsed < self.duration:
                return True
            return False
        if minutes_elapsed % self.interval < self.duration:
            return True
        return False

    def is_requirements_met(self, data: UserData) -> bool:
        if not self.requirements_json:
            return True

        requirements = json.loads(self.requirements_json)

        if "user_items" not in requirements:
            return False

        if "ge" not in requirements["user_items"]:
            return False

        operator = int.__ge__

        if requirements["user_items"]["ge"][1] == 2000:
            return operator(int(data.event_items), 2000)

        return False

    def is_recurring_questline(self) -> bool:
        return bool(self.next_period_start_date)

    def get_questlink_by_difficulty(self, difficulty: QuestlinkDifficulty):
        for quest in self.quests.values():
            if link := quest.get_questlink_by_difficulty(difficulty):
                return link
        return None

    def contains_questlink_quests(self) -> bool:
        for quest in self.quests.values():
            if quest.has_questlinks():
                return True
        return False

    def current_iteration_number(self) -> int | None:
        """Follows the logic outlined in:

        sources/ata/squid/core/models/quest/PeriodicModel.java

        Returns:
            None if the questline isn't recurring, otherwise it's current iteration number.
        """
        if not self.is_active():
            return None

        if not self.interval or not self.start_date or not self.period_start_date:
            return 0

        return int((self.period_start_date - self.start_date) / (self.interval * 60))


class Questlines(RootModel):
    root: dict[int, Questline]

    def get_questline(self, questline_id: int | str) -> Questline | None:
        return self.root.get(int(questline_id))

    def find_quest(self, quest_id: int | str) -> Quest | None:
        for questline_id, questline in self.root.items():
            if quest := questline.get_quest(quest_id):
                return quest
        return None
