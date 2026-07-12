from kaw import User
from kaw.tech_tree import CounterUnit

from .base import BaseTransmuteStrategy
from .enchant import SimpleEnchantStrategy


class SimpleTransmuteStrategy(BaseTransmuteStrategy):
    """A simple reference transmuting strategy.

    This strategy follows:
    """

    @classmethod
    def _is_item_equipped(cls, user: User, item: CounterUnit) -> int:
        """Check if an item is equipped as equipment."""
        return item.id in user.data.equipment

    @classmethod
    def evaluate(cls, user: User, item: CounterUnit, minimum_stats: int) -> bool:
        """Evaluate the item against the strategy.

        Returns:
            bool: True if the item should be transmuted, False otherwise.
        """
        # Do not transmute equipped items.
        if cls._is_item_equipped(user, item):
            return False
        # Transmute the item if it's at its target level.
        target_level = SimpleEnchantStrategy.evaluate(user, item, 0)
        if not (current_level := item.optionals_json.level):
            return False
        if current_level >= target_level:
            return True
        return False
