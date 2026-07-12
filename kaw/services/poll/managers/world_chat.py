import re
import time

from kaw import User
from kaw.models.poll_chat_model import GroupAnnouncementMessage

from .manager import Manager


class GroupAnnouncementMessageWithMainBarParsed(GroupAnnouncementMessage):
    main_bar_percent: int

    @classmethod
    def from_group_announcement(
        cls, advertisement: GroupAnnouncementMessage, main_bar_percent: int
    ):
        """Create an instance of GroupAnnouncementMessageWithMainBarParsed from GroupAnnouncementMessage."""
        data = advertisement.model_dump()
        data["main_bar_percent"] = main_bar_percent
        return cls(**data)


class WorldChatManager(Manager):
    """Handles world chat related actions."""

    def __init__(
        self,
        user: User,
    ):
        super().__init__(user)

    def parse_main_bar(self, message: str) -> int | None:
        """Parse the main bar percent from a message.

        Parses the percent from the following pattern:
            - 67%       - NOTH 44      - GOTH 78
            - G67/N44   - NOTH16

        Returns:
            The main bar percent (expressed as an integer) if found, else None.
        """
        # Pattern 1: Match "67%"
        match = re.search(r"(\d+)%", message)
        if match:
            return int(match.group(1))

        # Pattern 2: Match "NOTH 44", "GOTH 78"
        match = re.search(r"\b(goth|noth)\s+(\d+)\b", message, re.IGNORECASE)
        if match:
            return int(match.group(2))

        # Pattern 3: Match "NOTH43", "GOTH55", "N13", "G91"
        match = re.search(r"\b(noth|goth|n|g)(\d+)\b", message, re.IGNORECASE)
        if match:
            return int(match.group(2))

        return None

    def get_main_bars_from_world_chat(
        self,
    ) -> list[GroupAnnouncementMessageWithMainBarParsed]:
        """Return a dictionary containing main bar advertisements from world chat.

        Returns:
            dict: Dictionary containing information about the current main bar advertisements
                posted in world chat.
        """
        self.log("Fetching main bar advertisements from world chat.")

        main_bars = []
        current_time = time.time()
        world_chat_messages = self.poll_world_chat()

        for advertisement in world_chat_messages["clan_advertisements"]:
            if not advertisement.group_mission or not advertisement.end_date:
                continue
            if advertisement.end_date <= current_time:
                continue
            main_bar_percent = self.parse_main_bar(advertisement.message)
            if main_bar_percent:
                model = (
                    GroupAnnouncementMessageWithMainBarParsed.from_group_announcement(
                        advertisement, main_bar_percent
                    )
                )
                main_bars.append(model)

        return main_bars

    def go(self) -> None:
        pass
