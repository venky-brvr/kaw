import structlog

from kaw import User
from kaw.services import Service
from kaw.services.kingdom.factory import KingdomManagerFactory, KingdomTask
from kaw.services.kingdom.managers import Manager
from kaw.services.kingdom.managers.building import BuildingManager, BuildingStats

logger = structlog.get_logger()


class KingdomService(Service):
    """Kingdom service.

    Building ands selling buildings, exploring lands, viewing lands and buildings.
    """

    def __init__(self):
        super().__init__()

    def initialize_manager(
        self,
        task: KingdomTask,
        user: User,
    ) -> Manager:
        """Initialize a manager to handle the requested task.

        Args:

        """
        return KingdomManagerFactory.create(
            task=task,
            user=user,
        )

    def get_building_stats(self, user: User) -> BuildingStats:
        """Get the users building stats."""
        return BuildingManager(user).get_stats()

    def run_multiple(
        self,
        user: User,
        tasks: list[KingdomTask],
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
