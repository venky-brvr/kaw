from kaw import User

# from kaw.models import
from kaw.models import CollectUserRewardModel
from kaw.tech_tree import TechTree, tech_tree_path

from .manager import Manager


class InboxCollectionManager(Manager):
    """Inbox collection actions."""

    def __init__(
        self,
        user: User,
    ):
        super().__init__(user)
        self.tech_tree = TechTree(tech_tree_path)

    def handle_collection_response(self, response: CollectUserRewardModel) -> None:
        """Emit a log message based on the result of the collection."""
        if response.alert_message:
            self.log(details=f"Collection Alert: {response.alert_message}")
        for deposit in response.successful_deposits:
            item = self.tech_tree.get_counterunit(deposit.reward_id)
            if not item:
                self.log(details=f"Unknown Item Collected with ID: {deposit.reward_id}")
            else:
                self.log(details=f"Collected {deposit.count} {item.name}")

    def go(self) -> None:
        """Run the manager.

        Collect available inbox rewards.

        Todo:
            - Call get_user_quest_task_states after collecting.
        """
        self.log("Collecting inbox rewards.")

        # Call and discard.
        self.get_history_user_rewards()

        current_rewards = self.get_current_user_rewards()

        if not current_rewards.user_reward_inbox_results:
            return

        for reward in current_rewards.user_reward_inbox_results.values():
            if not reward.user_reward_inbox_id:
                continue
            collect_response = self.collect_inbox_reward(
                reward_id=reward.user_reward_inbox_id,
            )
            self.handle_collection_response(collect_response)
            self.sleep_random()
