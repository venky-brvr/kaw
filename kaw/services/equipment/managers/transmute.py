import random
import time
from enum import IntEnum

from kaw import User
from kaw.models import TransmuteModel
from kaw.services.equipment.managers.manager import Manager
from kaw.services.equipment.strategy.transmute import BaseTransmuteStrategy
from kaw.tech_tree import CounterUnit, TechTree, tech_tree_path


class TransmuteResult(IntEnum): ...


class TransmuteManager(Manager):
    # We assume the user is already logged in.
    def __init__(
        self,
        user: User,
    ):
        super().__init__(user)
        self.tech_tree = TechTree(tech_tree_path)

    def sleep_random(self):
        """Extra long sleep time for transmuting.

        It takes ~6 seconds to transmute an item on iOS.
        """
        time.sleep(
            random.uniform(5, 7.5) if random.random() < 0.9 else random.uniform(6, 15)
        )

    def check_item_equipped(self, item_id: int) -> bool:
        """Check if an item is equipped.

        In the KaW app, it is not possible to transmute equipped items.
        The item is equipped if it has a location or world other than 0.

        Args:
            item_id: The ID of the item to check.

        Returns:
            True if the item is equipped, False otherwise.
        """
        for equipment in self.user.data.inventory["13"]:
            if equipment["id"] != item_id:
                continue
            if equipment["location"] == 0 and equipment["world"] == 0:
                return False
            self.log(
                details="Skipping item: Item is equipped.",
                item_id=equipment["id"],
            )
            return True

        raise ValueError(f"Equipment with ID: {item_id} not found in inventory.")

    def handle_response(self, response: TransmuteModel, item: CounterUnit) -> None:
        """Handle the transmute response.

        Args:
            response: The request response.
            item: The item that was requested to transmute.
            transmute_to_id: The ID of the transmuted item.
        """
        if not response.user_item_updates:
            self.log(details="Transmute Failed.", item_id=item.id)
            return
        if not item.optionals_json.transmute_to_id:
            return
        transmute_to_id = item.optionals_json.transmute_to_id
        for update in response.user_item_updates:
            if (update.id == transmute_to_id) and update.count == 1:
                self.log(
                    details="Transmute Success.",
                    item_id=item.id,
                    new_item=transmute_to_id,
                )
                return
        return

    def go(self, minimum_stat: int, strategy: BaseTransmuteStrategy) -> None:
        """Run the manager.

        Enchant equipment that matches the desired strategy.
        """
        self.log("Checking for items to transmute.")

        equipments = self.user.data.inventory["13"]
        sorted_equipments = self.sort_equipment_by_stats(equipments)

        for equipment in sorted_equipments:
            if equipment["count"] < 1:
                continue
            from_item = self.tech_tree.get_counterunit(equipment["id"])
            if not from_item:
                self.log(details="Item not found in TechTree", item_id=equipment["id"])
                continue
            self.log(
                details=f"Checking Item: {from_item.name}",
                item_id=from_item.id,
            )
            # Make sure the item is transmutable.
            if not from_item.optionals_json.transmute_to_id:
                continue
            # Do not transmute equipped equipment.
            if self.check_item_equipped(equipment["id"]):
                continue
            # Make sure the item consumes aqua and inferno, otherwise
            # it isn't "standard" equipment - it might be war equipment, etc.
            if not (base_id := from_item.base_id):
                continue
            if not (base_item := self.tech_tree.get_counterunit(base_id)):
                continue
            next_item = self.get_next_level_of_item(base_item)
            if not next_item:
                continue
            if not self.check_item_consumption(base_item, next_item):
                continue
            # Now we know that the item is transmutable, and is a
            # "standard" piece of equipment.
            # Check the item against the strategy.
            if not strategy.evaluate(self.user, from_item, 0):
                continue
            self.log(
                details=f"Transmuting Item: {from_item.name}",
                item_id=from_item.id,
            )
            response = self.transmute_item(
                item_id=from_item.id,
                world=equipment["world"],
                location=equipment["location"],
            )
            self.handle_response(response, from_item)
            self.sleep_random()


# TODO: Enchant spy-heavy to Level 10.
