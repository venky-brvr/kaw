import random
import sys
import time
from abc import ABC, abstractmethod
from typing import Any

import structlog

from kaw import User
from kaw.tech_tree import TechTree, tech_tree_path

logger = structlog.get_logger()


class Manager(ABC):
    def __init__(
        self,
        user: User,
    ):
        self.user = user
        self.tech_tree = TechTree(tech_tree_path)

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

    def shutdown(self):
        sys.exit()

    def get_history_user_rewards(self):
        """Get the inbox history.

        The KaW application always calls this when the "Inbox"
        button is clicked, prior to calling current_user_rewards.

        Returns:
            HistoryUserRewardModel: The ...s
        """
        self.log(details="Fetching the reward inbox history.")
        response = self.user.history_user_rewards()
        return response

    def get_current_user_rewards(self):
        """Get the current inbox rewards.

        Returns:
            CurrentUserRewardModel: The ...
        """
        self.log(details="Fetching the current inbox rewards.")
        response = self.user.current_user_rewards()
        return response

    def collect_inbox_reward(self, reward_id: int):
        """Collect an inbox reward.

        Args:
            reward_id: The 'user_reward_inbox_id'. Is this the ID of the user?

        Returns:
            CollectInboxRewardModel: The ...
        """
        self.log(details="Collecting Inbox Reward", reward_id=reward_id)
        response = self.user.collect_user_reward(reward_inbox_id=reward_id)
        # After collecting, request the users quest task states.
        # This is performed by the KaW app after each collection.
        self.log("Fetching user quest task states.")
        self.user.get_user_quest_task_states()
        return response
