from kaw.services.legends.models import Questline

from .parser import Parser


class QuestlinkLegendParser(Parser):
    @classmethod
    def parse(cls, questlines: dict[int, Questline]) -> dict[int, Questline]:
        return {
            questline.id: questline
            for questline in questlines.values()
            if questline.contains_questlink_quests()
        }


class RecurringLegendParser(Parser):
    @classmethod
    def parse(cls, questlines: dict[int, Questline]) -> dict[int, Questline]:
        return {
            questline.id: questline
            for questline in questlines.values()
            if questline.next_period_start_date
        }


class StandardLegendParser(Parser):
    @classmethod
    def parse(cls, questlines: dict[int, Questline]) -> dict[int, Questline]:
        return {
            questline.id: questline
            for questline in questlines.values()
            if not (
                questline.contains_questlink_quests()
                or questline.next_period_start_date
            )
        }
