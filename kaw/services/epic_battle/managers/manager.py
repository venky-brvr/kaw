import random
import time
from abc import ABC, abstractmethod
from typing import Any

import structlog

from kaw import User
from kaw.models import (
    EpicBattleFightModel,
    GetGuildModel,
    GetMissionModel,
    GetTargetModel,
)

logger = structlog.get_logger()


class Manager(ABC):
    def __init__(
        self,
        user: User,
    ):
        self.user = user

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

    def sleep_random(self) -> None:
        """Sleep for a random amount of time."""
        time.sleep(
            random.uniform(0.5, 2) if random.random() < 0.9 else random.uniform(2, 10),
        )

    def sleep_random_short(self) -> None:
        """Sleep for a random amount of time."""
        time.sleep(random.uniform(0.2, 0.8))

    def attack_epic_battle(self, instance_id: int) -> EpicBattleFightModel:
        response = self.user.attack_epic_battle(instance_id)
        return response

    def scout_epic_battle(self, instance_id: int) -> EpicBattleFightModel:
        response = self.user.scout_epic_battle(instance_id)
        return response

    def assassinate_epic_battle(self, instance_id: int) -> EpicBattleFightModel:
        response = self.user.assassinate_epic_battle(instance_id)
        return response

    def steal_epic_battle(self, instance_id: int) -> EpicBattleFightModel:
        response = self.user.steal_epic_battle(instance_id)
        return response

    def item_epic_battle(self, instance_id: int, item_id: int) -> EpicBattleFightModel:
        response = self.user.item_epic_battle(instance_id, item_id)
        return response

    def get_mission(self, guild_id: int) -> GetMissionModel:
        response = self.user.get_mission(guild_id)
        return response

    def get_guild(self, guild_id: int) -> GetGuildModel:
        response = self.user.get_guild(guild_id)
        return response

    def get_target(self, instance_id: int) -> GetTargetModel:
        response = self.user.get_target(instance_id)
        return response
