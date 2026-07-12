import structlog

from kaw import User
from kaw.services import Service
from kaw.services.ally.factory import AllyManagerFactory, AllyTask
from kaw.services.ally.managers import HireAllyManager, Manager

logger = structlog.get_logger()


class AllyService(Service):
    """Ally service.

    Allies.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: AllyTask,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return AllyManagerFactory.create(
            task=task,
            user=user,
        )

    def hire(self, user: User, cost: int, num_to_buy: int) -> None:
        "Hires allies"
        manager = HireAllyManager(user=user)
        manager.go(cost, num_to_buy)

    def run_multiple(
        self,
        user: User,
        tasks: list[AllyTask],
        **kwargs,
    ) -> None:
        """Run multiple tasks on a pre-initialized user.

        Args:
            user: The User object to execute the tasks on.
            tasks: A list of Ally tasks to run.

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
