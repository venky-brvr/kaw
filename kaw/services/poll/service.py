import structlog
from kaw import User

from kaw.services import Service
from kaw.services.poll.factory import PollManagerFactory, PollTask
from kaw.services.poll.managers import Manager
from kaw.services.poll.managers.world_chat import (
    GroupAnnouncementMessageWithMainBarParsed,
    WorldChatManager,
)

logger = structlog.get_logger()


class ChatService(Service):
    """Epic battle service.

    Attacking, assassinating, scouting and stealing epic battles.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: PollTask,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return PollManagerFactory.create(
            task=task,
            user=user,
        )

    def get_main_bars_from_world_chat(
        self, user: User
    ) -> list[GroupAnnouncementMessageWithMainBarParsed]:
        """Return a dictionary containing main bar advertisements from world chat.

        Returns:
            dict: Dictionary containing information about the current main bar advertisements
                posted in world chat.
        """
        return WorldChatManager(user).get_main_bars_from_world_chat()

    def run_multiple(
        self,
        user: User,
        tasks: list[PollTask],
        **kwargs,
    ) -> None:
        """Run multiple tasks on a pre-initialized user.

        Args:
            user: The User object to execute the tasks on.
            tasks: A list of Equipment tasks to run.

        Returns:
            None.
        """
        if not tasks or not user:
            return

        for task in tasks:
            manager = self.initialize_manager(
                task=task,
                user=user,
            )
            manager.go(**kwargs)
