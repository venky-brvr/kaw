from kaw.services.legends.models import Questline

from .parser import Parser


class CollectLegendParser(Parser):
    @classmethod
    def parse(cls, questlines: dict[int, Questline]) -> dict[int, Questline]:
        return questlines
