import sys
from abc import ABC, abstractmethod
from typing import Any, TypedDict

import structlog

from kaw import User
from kaw.models.poll_chat_model import (
    ClanChatMessage,
    GlobalMessage,
    GroupAnnouncementMessage,
    GuildChatMessage,
)

logger = structlog.get_logger()


class WorldChatMessages(TypedDict):
    messages: list[GlobalMessage]
    clan_advertisements: list[GroupAnnouncementMessage]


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

    def poll_clan_chat(self) -> list[GuildChatMessage] | None:
        """Poll clan chat once for messages.

        Returns:
            xxx: The ...s
        """
        self.log(details="Fetching clan chat messages.")
        response = self.user.poll_chat()
        return response.guild_chat

    def poll_world_chat(self) -> WorldChatMessages:
        """Poll world chat once for messages.

        Returns:
            xxx: The ...s
        """
        self.log(details="Fetching world chat messages.")
        response = self.user.poll_chat()

        return {
            "messages": response.global_messages,
            "clan_advertisements": response.group_announcement_messages,
        }

    def poll_ally_chat(self) -> list[ClanChatMessage]:
        """Poll world chat once for messages.

        Returns:
            xxx: The ...s
        """
        self.log(details="Fetching ally chat messages.")
        response = self.user.poll_chat()
        # Internally, allies are called your "clan".
        # Ally chat is "clan chat".
        return response.clan_chat
