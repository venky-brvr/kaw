"""Managers for facilitating common activities like building transactions, etc."""

import json
from typing import ClassVar, Dict, Optional

from .exceptions import FIGHT_EXCEPTIONS, APIError
from .interface import (
    FightManagerInterface,
    KingdomManagerEventInfo,
    KingdomManagerEventInterface,
    KingdomManagerInterface,
)
from .models.login_model import NewItem
from .structs import FightEvent, JSONType, KingdomEvent, UserData
from .tech_tree import TechTree, tech_tree_path


class FightManager(FightManagerInterface[JSONType]):
    """Called after each PvP/PvE action is performed.

    Custom behaviour can be defined by creating a new manager implementing the interface
    or by subclassing this class. The custom class can be specified in client calls
    to 'attack()', 'assassinate()', 'steal(), and 'scout()':

    user.attack(123456, manager=MyCustomManager)

    The custom class MUST implement the 'FightManagerInterface'.

    Args:
    ----
        FightManagerInterface: The abstract interface.

    Raises:
    ------
        NotEnoughUnitsError: _description_
        DefenderTooWeakError: _description_
        OutOfRangeError: _description_
        APIError: _description_
    """

    def event(
        self,
        response: JSONType,
        source: Optional[FightEvent] = None,
        data: Optional[UserData] = None,
    ) -> None:
        """Handle a fight event.

        Args:
        ----
            source (str): The type of action.
            data (UserData): User data.
            response (dict): The JSON request response.
        """
        if "exception" not in response or not isinstance(response, dict):
            return

        response_exception = response["exception"]

        for message, exception in FIGHT_EXCEPTIONS.items():
            if message in response_exception:
                raise exception(response_exception, source, data)

        # If no match was found, raise a general error.
        raise APIError(response_exception)


class SellBuildingEvent(KingdomManagerEventInterface[JSONType]):
    """Events that occur when a building is sold.

    Generally, when a building is sold that building should be removed
    from the internal buildings state and the land it occupied should be
    marked as open.
    """

    def execute(self, info: KingdomManagerEventInfo[JSONType]) -> None:
        """Handle building sale events."""
        if (
            info.world not in info.data.buildings
            or info.location not in info.data.buildings[info.world]
        ):
            raise KeyError(
                f"Land={info.location}, world={info.world}, "
                f"buildings={info.data.buildings}.",
            )

        info.data.buildings[info.world].pop(info.location)

        if info.world not in info.data.open_lands:
            info.data.open_lands[info.world] = []

        info.data.open_lands[info.world].append(info.location)


class PurchaseBuildingEvent(KingdomManagerEventInterface[JSONType]):
    """Events that occur when a building is sold.

    Generally, when a building is sold that building should be removed
    from the internal buildings state and the land it occupied should be
    marked as open.
    """

    def execute(self, info: KingdomManagerEventInfo[JSONType]) -> None:
        """Handle building purchase events."""
        if not info.building_id:
            raise ValueError(
                "a value for 'building_id' is required.",
            )  # TODO: Custom exception?

        data = info.data

        if (
            info.world not in data.open_lands
            or info.location not in data.open_lands[info.world]
        ):
            raise KeyError(
                f"Land={info.location}, world={info.world}, "
                f"open lands={data.open_lands}.",
            )

        if info.world not in data.buildings:
            data.buildings[info.world] = {}

        data.buildings[info.world][info.location] = {
            "id": info.building_id,
            "level": 1,
        }

        data.open_lands[info.world].remove(info.location)


class UpgradeBuildingEvent(KingdomManagerEventInterface[JSONType]):
    """Events that occur when a building is sold.

    Generally, when a building is sold that building should be removed
    from the internal buildings state and the land it occupied should be
    marked as open.
    """

    def execute(self, info: KingdomManagerEventInfo[JSONType]) -> None:
        """Handle building upgrade events."""
        if not info.building_level:
            raise ValueError(
                "a valuefor 'building_level' is required.",
            )  # TODO: Custom exception?

        data = info.data

        if (
            info.world not in data.buildings
            or info.location not in data.buildings[info.world]
        ):
            raise KeyError(
                f"Land={info.location}, world={info.world}, "
                f"buildings={data.buildings}.",
            )

        data.buildings[info.world][info.location]["level"] = info.building_level


class LandPurchaseEvent(KingdomManagerEventInterface[JSONType]):
    """Events that occur when a building is sold.

    Generally, when a building is sold that building should be removed
    from the internal buildings state and the land it occupied should be
    marked as open.
    """

    def execute(self, info: KingdomManagerEventInfo[JSONType]) -> None:
        """Handle land purchase events."""
        data = info.data

        if (
            info.world in data.buildings and info.location in data.buildings[info.world]
        ) or (
            info.world in data.open_lands
            and info.location in data.open_lands[info.world]
        ):
            raise KeyError(
                f"Land={info.location}, world={info.world}, "
                f"open lands={data.open_lands}, buildings={data.buildings}.",
            )

        data.open_lands.setdefault(info.world, []).append(info.location)


class KingdomManager(KingdomManagerInterface[JSONType]):
    """Kingdom event transaction handler.

    Updates the internal building and land store after successful kingdom transactions.
    """

    def __init__(self) -> None:
        self.events: Dict[KingdomEvent, KingdomManagerEventInterface[JSONType]] = {
            KingdomEvent.SALE: SellBuildingEvent(),
            KingdomEvent.PURCHASE: PurchaseBuildingEvent(),
            KingdomEvent.UPGRADE: UpgradeBuildingEvent(),
            KingdomEvent.LAND: LandPurchaseEvent(),
        }

    def event(self, info: KingdomManagerEventInfo[JSONType]) -> None:
        """Manage a building / kingdom transaction.

        Args:
            info: The event info.
        """
        event = self.events.get(info.source)

        if not event:
            raise ValueError(f"invalid KingdomEvent type {info.source}")

        event.execute(info)


class NewItemManager:
    """Handle new item updates to the TechTree."""

    OPTIONALS: ClassVar = [
        "attack",
        "defense",
        "spy_attack",
        "spy_defense",
        "percentage",
        "transmute_to_id",
        "transmute_from_id",
        "level",
        "conversion_map",
        "showcase_filter_type",
        "tradeable",
        "sort_rank",
        "active_start_date",
        "active_end_date",
        "pve_plunder",
        "reward_cost",
        "daily_limit",
        "combination_map",
        "purchase_required_items",
        "upgrade_map",
        "box_cost_type",
        "box_cost_amount",
        "buy_item_disabled",
        "collection_pack_id",
        "deconstruct",
    ]

    @classmethod
    def update(cls, response_json: JSONType) -> None:
        """Write new items to the TechTree.

        Args:
            response_json: A dictionary containing a "new_items" key.
        """
        if not isinstance(response_json, dict):
            return
        if "new_items" not in response_json:
            return
        if not response_json["new_items"]:
            return
        if not tech_tree_path:
            # No local TechTree configured, so there is nowhere to store new items.
            return

        new_items = [NewItem.model_validate(x) for x in response_json["new_items"]]

        # Initialize the database.
        db = TechTree(tech_tree_path)

        for item in new_items:
            if not item.id:
                continue
            optionals = {
                k: v for k, v in item.model_dump().items() if k in cls.OPTIONALS
            }
            if db.get_counterunit(item.id):
                continue
            optionals_json = json.dumps(optionals)
            # Remove all whitespace.
            optionals_json_stripped = "".join(optionals_json.split())
            db.create_counterunit_from_model(item, optionals_json_stripped)
