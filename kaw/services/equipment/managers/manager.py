import random
import sys
import time
from abc import ABC, abstractmethod
from typing import Any, Literal

import structlog

from kaw import User
from kaw.models import (
    EnchantModel,
)
from kaw.parser.ids import Items
from kaw.structs import UserItem
from kaw.tech_tree import CounterUnit, TechTree, tech_tree_path

logger = structlog.get_logger()


class Manager(ABC):
    def __init__(
        self,
        user: User,
    ):
        self.user = user
        self.tech_tree = TechTree(tech_tree_path)

    def log(self, details: str, **kwargs: Any) -> None:
        """Emit a log message.

        Args:
            details: The details of the event.
            kwargs: Additional key/value pairs to include in the log message.
        """
        logger.info(
            event=details,
            email=self.user.email,
            username=self.user.data.username,
            **kwargs,
        )

    @abstractmethod
    def go(self) -> None: ...

    def shutdown(self):
        sys.exit()

    def sleep_random(self):
        """Sleep for a random amount of time."""
        time.sleep(random.uniform(2, 6))

    def sleep_random_fast(self):
        """Sleep for a random amount of time."""
        time.sleep(
            random.uniform(0.8, 2.4) if random.random() < 0.9 else random.uniform(2, 10)
        )

    # TODO: Validate enchant (make sure its below max level)

    def enchant_item(
        self, item_id: int, upgrade_id: int, world: int, location: int
    ) -> EnchantModel | None:
        # TODO:
        # Only enchant items if getInventoryCount() > 0, otherwise
        # there is some weird rules about this.
        # I think if its not equipped, you send location: 0, world: 0
        # And if it is equipped, you send world: 0 and the location where it is
        # equipped.
        from_item = self.tech_tree.get_counterunit(item_id)
        if not from_item:
            return

        self.log(
            f"Enchanting Item: {from_item.name}",
            to_level=(from_item.optionals_json.level or 0) + 1,
            item_id=from_item.id,
        )

        try:
            response = self.user.enchant_item(item_id, upgrade_id, world, location)
        except Exception as e:
            self.log(f"Error Enchanting: {e}.", item_id=item_id)
            self.shutdown()
        return response

    def transmute_item(self, item_id, world, location) -> Any:
        try:
            response = self.user.transmute_item(item_id, world, location)
        except Exception as e:
            self.log(f"Error Transmuting: {e}.", item_id=item_id)
            self.shutdown()
        return response

    def get_next_level_of_item(self, item: CounterUnit) -> CounterUnit | Literal[False]:
        """Check if an item has a next level available to enchant.

        Args:
            item: The item to check.

        Returns:
            A CounterUnit of the next level of the item, or False.
        """
        if not item.base_id:
            return False
        current_level = item.optionals_json.level or 0
        next_level = current_level + 1
        next = self.tech_tree.get_counterunit_by_level(
            base_id=item.base_id,
            level=next_level,
        )
        if not next:
            self.log(
                "Unable to find the next level of item in TechTree.",
                base_id=item.base_id,
                next_level=next_level,
            )
        return next or False

    def sort_equipment_by_stats(self, equipments: list[UserItem]):
        """Sort a list equipment by total stat in descending order.

        Args:
            equipments: The list of equipment to sort.
        """
        equipment_ids = [x["id"] for x in equipments]
        counterunits = {
            unit.id: unit for unit in self.tech_tree.get_counterunits(equipment_ids)
        }

        if not counterunits:
            return []

        return sorted(
            equipments,
            key=lambda equipment: (
                counterunits[equipment["id"]].total_stats()
                if equipment["id"] in counterunits
                else 0
            ),
            reverse=True,
        )

    def check_item_consumption(
        self,
        from_item: CounterUnit,
        to_item: CounterUnit,
    ) -> bool:
        """Check that an item only consumes the expected items during enchantment.

        The expected items are:
         - Aqua
         - Inferno
         - The previous level of the item

        If the enchantment consumes any other unknown item, we opt not to proceed with
        enchantment / transmutation to mitigate risk.

        This has the implicit outcome of ignoring avatars, war equipment (consumes mithril), etc.
        And the explicit outcome of ignoring items that are not "standard equipment", like special
        event items.

        Args:
            from_item:
            to_item:

        Returns:
            True if proceed, False otherwise.
        """
        if not to_item.optionals_json.conversion_map:
            return False
        conversions = to_item.optionals_json.conversion_map
        # Is the conversion_map unfamiliar?
        if "1" not in conversions:
            self.log("Unfamiliar conversion_map format for item.", item_id=to_item.id)
            return False
        inputs = conversions["1"].input_items

        # The allowed consumptions are aqua, inferno and the source item.
        allowed = [Items.AQUA.value, Items.INFERNO.value, from_item.id]
        if not all(input_.item_id in allowed for input_ in inputs):
            self.log(
                "Skipping item: Items enchant recipe consumes item other than aqua and inferno.",
                item_id=from_item.id,
            )
            return False
        return True
