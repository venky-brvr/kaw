from abc import ABC, abstractmethod
from random import randint, random

BASE_STOP_CHANCE = 1
STOP_GROWTH_RATE = 0.1
FULL_UNLOAD_CHANCE = 0.6


class Randomizer(ABC):
    @abstractmethod
    def should_continue(self):
        pass


class ActionRandomizer(Randomizer):
    def __init__(self) -> None:
        super().__init__()
        self.count = 0
        self.will_full_unload = random() < FULL_UNLOAD_CHANCE

    def calculate_stop_chance(self):
        stop_chance = BASE_STOP_CHANCE * (1 + 2.1 ** (STOP_GROWTH_RATE * (self.count)))
        return min(stop_chance, 100)

    def should_continue(self):
        if self.will_full_unload:
            return True

        self.count += 1
        stop_chance = self.calculate_stop_chance()
        chance = randint(1, 100)
        return not chance <= stop_chance
