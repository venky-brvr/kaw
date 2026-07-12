from abc import ABC, abstractmethod

from kaw.services.legends.models import Questline


class Parser(ABC):
    @classmethod
    @abstractmethod
    def parse(cls, questlines: dict[int, Questline]) -> dict[int, Questline]: ...


class GenericParser(Parser):
    @classmethod
    def parse(cls, questlines: dict[int, Questline]) -> dict[int, Questline]:
        return questlines
