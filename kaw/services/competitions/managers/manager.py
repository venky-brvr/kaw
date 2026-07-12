import random
import sys
import time
from abc import ABC, abstractmethod
from typing import Any

import structlog

from kaw import User
from kaw.models import CollectCompetitionRewardsModel, GetCompetitionGameStateModel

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

    def shutdown(self):
        sys.exit()

    def sleep_random(self):
        """Sleep for a random amount of time."""
        time.sleep(
            random.uniform(0.8, 2.4) if random.random() < 0.9 else random.uniform(2, 10)
        )

    def get_competition_progress(self) -> GetCompetitionGameStateModel:
        """Fetch the current competition game state for the account.

        Returns:
            GetCompetitionGameStateModel
        """
        self.log(details="Fetching the competition game state.")
        return self.user.get_competition_game_state()

    def collect_competition(
        self, competition_instance_id: int, level: int
    ) -> CollectCompetitionRewardsModel:
        """Collect a competition.

        Args:
            competition_instance_id: The competition instance ID.
            level: The level of the competition to collect.

        Returns:
            CollectCompetitionRewardsModel
        """
        self.log(
            details="Collecting Competition",
            competition_instance_id=competition_instance_id,
            level=level,
        )
        return self.user.collect_competition_rewards(competition_instance_id, level)
