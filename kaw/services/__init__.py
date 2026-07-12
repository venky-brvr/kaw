from .base import Service  # This import first, otherwise break.

from .ally import AllyService
from .boxes import BoxService
from .competitions import CompetitionService
from .epic_battle import EpicBattleService
from .equipment import EquipmentService
from .kingdom import KingdomService
from .legends import LegendService
from .poll import ChatService
from .rewards import InboxRewardsService

__all__ = [
    "Service",
    "AllyService",
    "BoxService",
    "CompetitionService",
    "EpicBattleService",
    "EquipmentService",
    "KingdomService",
    "LegendService",
    "ChatService",
    "InboxRewardsService",
]
