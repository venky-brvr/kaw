import structlog
from kaw import User

from kaw.services import Service
from kaw.services.boxes.factory import BoxManagerFactory, BoxTask
from kaw.services.boxes.managers import Manager

logger = structlog.get_logger()


class BoxService(Service):
    """Epic battle service.

    Attacking, assassinating, scouting and stealing epic battles.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: BoxTask,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return BoxManagerFactory.create(
            task=task,
            user=user,
        )

    def open_free_boxes(self, user: User):
        """Open free boxes."""
        self.run_multiple(user, [BoxTask.OPEN])

    def run_multiple(
        self,
        user: User,
        tasks: list[BoxTask],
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
