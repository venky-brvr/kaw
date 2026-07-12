from abc import ABC, abstractmethod
from typing import TypedDict

from kaw import User
from kaw.tech_tree import CounterUnit


class StatRange(TypedDict):
    min_stat: int
    """The bottom of the stat range inclusive."""

    max_stat: int
    """The top of the stat range exclusive"""

    target_level: int
    """The level to enchant equipment in this range to."""


type StatRanges = list[StatRange]


class BaseEnchantStrategy(ABC):
    """Enchant strategy interface."""

    @classmethod
    @abstractmethod
    def evaluate(self, user: User, item: CounterUnit, minimum_stats: int) -> int: ...


class BaseTransmuteStrategy(ABC):
    """Transmute strategy interface."""

    @classmethod
    @abstractmethod
    def evaluate(self, user: User, item: CounterUnit, minimum_stats: int) -> bool: ...
