from random import randrange
import time

from kaw import User
from kaw.common import human_readable

from .manager import Manager


class HireAllyManager(Manager):
    """Handles hiring allies."""

    def __init__(
        self,
        user: User,
    ):
        super().__init__(user)

    def go(self, cost: int, num_to_buy: int) -> None:
        """Run the manager.

        Hires desires amount of allies at desired cost
        """
        self.log("Hiring Allies.", count=num_to_buy, cost=human_readable(cost))
        current_gold = self.user.data.gold or 0
        allies_hired = offset = 0
        while allies_hired < num_to_buy:
            ally_list = self.user.search_allies(cost, offset)
            for ally in ally_list.users:
                if current_gold <= ally.cost:
                    self.log(
                        details=f"Not enough gold to purchase ally",
                    )
                    return
                purchase_response = self.user.purchase_ally(ally.user_id)
                self.log(
                    details=f"Hired Ally: {ally.username}, Price: {human_readable(ally.cost)}",
                )
                allies_hired += 1
                if purchase_response.bank_account:
                    current_gold = purchase_response.bank_account.balance
            offset += 50
