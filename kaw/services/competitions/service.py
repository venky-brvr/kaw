import structlog

from kaw import User
from kaw.services import Service
from kaw.services.competitions.factory import CompetitionManagerFactory, CompetitionTask
from kaw.services.competitions.managers import Manager

logger = structlog.get_logger()


class CompetitionService(Service):
    """Competition service."""

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: CompetitionTask,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return CompetitionManagerFactory.create(
            task=task,
            user=user,
        )

    def run_multiple(
        self,
        user: User,
        tasks: list[CompetitionTask],
        **kwargs,
    ) -> None:
        """Run multiple tasks on a pre-initialized user.

        Args:
            user: The User object to execute the tasks on.
            tasks: A list of competition tasks to run.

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

    def collect_competitions(self, user: User) -> None:
        """Collect available competitions.

        Args:
            user: The user to collect competitions. Must be logged in.
        """
        return self.run_multiple(user=user, tasks=[CompetitionTask.COLLECT])
