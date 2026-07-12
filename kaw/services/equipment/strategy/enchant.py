from kaw import User
from kaw.tech_tree import CounterUnit

from .base import BaseEnchantStrategy, StatRanges

ENCHANT_RANGES: StatRanges = [
    {
        "min_stat": 300_000_000,
        "max_stat": 600_000_000,
        "target_level": 4,
    },
    {
        "min_stat": 600_000_000,
        "max_stat": 1_200_000_000,
        "target_level": 5,
    },
    {
        "min_stat": 1_200_000_000,
        "max_stat": 2_400_000_000,
        "target_level": 6,
    },
    {
        "min_stat": 2_400_000_000,
        "max_stat": 100_000_000_000_000_000,  # Definitely Infinity!
        "target_level": 10,
    },
]


class SimpleEnchantStrategy(BaseEnchantStrategy):
    """A simple reference enchanting strategy.

    This strategy follows:

    If the total stats, s, of the item is:

    - 300,000,000 <= s < 600,000,000     --- Enchant to Level 4.
    - 600,000,000 <= s < 1,200,000,000     --- Enchant to Level 5.
    - 1,200,000,000 <= s < 2,400,000,000   --- Enchant to Level 6.
    - 2,400,000,000 <= s < Infinity      --- Enchant to Level 10.
    """

    @classmethod
    def _get_target_level(cls, stat: float) -> int:
        """Get the target level for a stat."""
        for stat_range in ENCHANT_RANGES:
            if stat_range["min_stat"] <= stat < stat_range["max_stat"]:
                return stat_range["target_level"]
        return 0

    @classmethod
    def evaluate(cls, user: User, item: CounterUnit, minimum_stats: int) -> int:
        """Evaluate the item against the strategy.

        Returns:
            int: The target enchantment level for the item. 0 if the item should not be
            enchanted.
        """
        return cls._get_target_level(item.total_stats())
