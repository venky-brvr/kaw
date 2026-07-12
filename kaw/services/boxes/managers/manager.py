import random
import sys
import time
from abc import ABC, abstractmethod
from typing import Any

import structlog

from kaw import User
from kaw.models import OpenBoxModel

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

    def open_box(self, item_id: int) -> OpenBoxModel:
        self.log(details="Opening Box", box_id=item_id)
        response = self.user.open_box(item_id)
        return response
