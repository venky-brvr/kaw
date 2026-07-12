from kaw import User
from kaw.models import CollectCompetitionRewardsModel

from .manager import Manager


class CollectCompetitionManager(Manager):
    """Handles world chat related actions."""

    def __init__(
        self,
        user: User,
    ):
        super().__init__(user)

    def handle_response(
        self,
        level: int,
        competition_instance_id: int,
        response: CollectCompetitionRewardsModel,
    ) -> None:
        """Emit a log message after collecting."""
        for instance in response.game_state_update.competition_progresses.values():
            if instance.competition_instance_id != competition_instance_id:
                continue
            if level in instance.levels_collected:
                self.log(
                    details=f"Collected Competition {competition_instance_id} - Level: {level}.",
                    competition_instance_id=competition_instance_id,
                    level=level,
                )

        if not response.player_packet.user_item_updates:
            return

        for item_update in response.player_packet.user_item_updates:
            if not (item := item_update.item):
                continue
            self.log(
                details=f"Item Collected: {item.name}. New Total: {item_update.count}",
                competition_instance_id=competition_instance_id,
                level=level,
            )

    def go(self) -> None:
        """Collect available competitions."""
        self.log("Checking for competitions that are available to collect.")
        state = self.get_competition_progress()
        competition_progress = state.competition_progresses
        for progress in competition_progress.values():
            if not (uncollected_levels := progress.uncollected_levels):
                continue
            # Competition tiers should always be collected in ascending order.
            uncollected_levels.sort()
            for level in uncollected_levels:
                response = self.collect_competition(
                    competition_instance_id=progress.competition_instance_id,
                    level=level,
                )
                self.handle_response(
                    level=level,
                    competition_instance_id=progress.competition_instance_id,
                    response=response,
                )
                self.sleep_random()

            self.sleep_random()
