from enum import IntEnum

from kaw.models import EnchantModel
from kaw.parser.ids import Items
from kaw.services.equipment.managers.manager import Manager
from kaw.services.equipment.strategy.enchant import BaseEnchantStrategy
from kaw.tech_tree import CounterUnit


class EnchantmentResult(IntEnum):
    ENCHANTMENT_RESULT_FAILURE_ALTERNATIVE_OUTPUT = 2
    ENCHANTMENT_RESULT_FAILURE_NO_CHANGE = 1
    ENCHANTMENT_RESULT_NO_OUTPUT = 3
    ENCHANTMENT_RESULT_SUCCESS = 0


class EnchantManager(Manager):
    """Enchant equipment."""

    def check_elements(self, from_item: CounterUnit, to_item: CounterUnit) -> bool:
        """Check that the user has sufficient aqua and inferno to perform the enchantment.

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

        # Make sure we have sufficient elements available.
        for input in inputs:
            if input.item_id == Items.AQUA.value:
                if self.user.data.aqua < input.count:
                    self.log(details="Not Proceeding: Insufficient Aqua Remaining.")
                    return False
            if input.item_id == Items.INFERNO.value:
                if self.user.data.inferno < input.count:
                    self.log(details="Not Proceeding: Insufficient Aqua Remaining.")
                    return False

        return True

    def handle_response(self, response: EnchantModel) -> tuple[int, CounterUnit]:
        """Handle an enchant response.

        Args:
            response: The response model.

        Returns:
            int, in t: The new level of the item and the new item.
        """
        current_level = new_item = None

        for item in response.user_item_updates:
            counterunit = self.tech_tree.get_counterunit(item.id)
            if counterunit and counterunit.is_equipment():
                current_level = counterunit.optionals_json.level or 0
                new_item = counterunit
            if item.id == Items.AQUA.value:
                self.user.data.aqua = item.count
            if item.id == Items.INFERNO.value:
                self.user.data.inferno = item.count

        match response.result:
            case EnchantmentResult.ENCHANTMENT_RESULT_SUCCESS:
                self.log(
                    details="Enchant Successful",
                    level=current_level,
                    aqua=self.user.data.aqua,
                    inferno=self.user.data.inferno,
                    item=new_item.name if new_item else "",
                )
            case (
                EnchantmentResult.ENCHANTMENT_RESULT_FAILURE_NO_CHANGE
                | EnchantmentResult.ENCHANTMENT_RESULT_FAILURE_ALTERNATIVE_OUTPUT
            ):
                self.log(
                    details="Enchantment Failed",
                    level=current_level,
                    aqua=self.user.data.aqua,
                    inferno=self.user.data.inferno,
                    item=new_item.name if new_item else "",
                )
            case _:
                pass

        if current_level is None or new_item is None:
            raise ValueError(
                "Unable to parse the new current level or new item from the enchant response.",
                current_level,
                new_item,
            )
        return current_level, new_item

    def enchant_to_level(
        self,
        from_item: CounterUnit,
        to_level: int,
        world: int,
        location: int,
    ) -> None:
        """Enchant an item to the specified level.

        Args:
            from_item: The item to enchant.
            to_level: The target level to enchant the item to.
            world: The world. 0 if the item is not equipped.
            location: The location. 0 if the item is not equipped.
        """
        self.log(
            details=f"Checking Item: {from_item.name}",
            item_id=from_item.id,
            enchant_to_level=to_level,
        )

        current_level = from_item.optionals_json.level or 0

        if current_level >= to_level:
            self.log(
                details="Item is already at desired level.",
                to_level=to_level,
                current_level=current_level,
            )

        while current_level < to_level:
            self.sleep_random_fast()
            if not from_item.optionals_json.upgrade_map:
                return
            upgrade_id = from_item.optionals_json.upgrade_map["1"].conversion_id
            if not (to_item := self.get_next_level_of_item(from_item)):
                return
            if not self.check_item_consumption(from_item, to_item):
                return
            if not self.check_elements(from_item, to_item):
                return
            response = self.enchant_item(from_item.id, upgrade_id, world, location)
            current_level, from_item = self.handle_response(response)

    def go(self, minimum_stat: int, strategy: BaseEnchantStrategy) -> None:
        """Run the manager.

        Enchant equipment that matches the desired strategy.
        """
        self.log("Checking for items to enchant.")

        equipments = self.user.data.inventory["13"]
        sorted_equipments = self.sort_equipment_by_stats(equipments)

        for equipment in sorted_equipments:
            if equipment["count"] < 1:
                continue
            from_item = self.tech_tree.get_counterunit(equipment["id"])
            if not from_item:
                self.log(details="Item not found in TechTree", item_id=equipment["id"])
                continue
            target_level = strategy.evaluate(self.user, from_item, 0)
            if not target_level:
                self.log(
                    "Enchant strategy did not return a target level for item.",
                    item_id=from_item.id,
                )
                continue
            self.enchant_to_level(
                from_item=from_item,
                to_level=target_level,
                world=equipment["world"],
                location=equipment["location"],
            )
            self.sleep_random()


# TODO: Enchant spy-heavy to Level 10.
