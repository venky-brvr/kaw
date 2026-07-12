"""Enums and dataclasses."""

from dataclasses import dataclass, field
from enum import Enum, IntEnum
from typing import (
    Any,
    ClassVar,
    Dict,
    List,
    Literal,
    Optional,
    Protocol,
    TypeAlias,
    TypedDict,
)

MIN_ARGS = 2


class IsDataclass(Protocol):
    """Dataclass protocol."""

    __dataclass_fields__: ClassVar[Dict[str, Any]]


class BuildingData(TypedDict):
    """The data for a building."""

    id: int
    level: int


Buildings: TypeAlias = Dict[int, Dict[int, BuildingData]]


QuestlineIds: TypeAlias = List[int]


Equipment: TypeAlias = List[int]


CollectableCompetitionIds: TypeAlias = Dict[int, List[int]]


ExploredLands: TypeAlias = Dict[int, List[int]]


OpenLands: TypeAlias = Dict[int, List[int]]


# A type alias for type-hinting JSON types.
JSONType: TypeAlias = Dict[str, Any] | List["JSONType"]


class ModifiedEventInfo(TypedDict):
    id: int
    """The ID of the event."""

    item_id: int
    """The ID of the item that the event tracks. This will be the ID of the item tracked
    by the events main legend, or Victory Tokens for the war leaderboard, etc."""

    name: str
    details: str
    start_date: int
    end_date: int
    clean_up_date: int


class UserItem(TypedDict):
    id: int
    count: int
    expired_date: Optional[int]
    world: int
    location: int
    last_modified: Optional[int]


Inventory: TypeAlias = dict[str, list[UserItem]]


class FightEvent(str, Enum):
    """Classification of epic battle fight events types."""

    ATTACK = "attack"
    ASSASSINATE = "assassinate"
    SCOUT = "scout"
    STEAL = "steal"
    ITEM = "item"


TROOP_ACTIONS = [FightEvent.ATTACK]


SPY_ACTIONS = [
    FightEvent.ASSASSINATE,
    FightEvent.SCOUT,
    FightEvent.STEAL,
]


class KingdomEvent(str, Enum):
    """Classification of kingdom events types."""

    SALE = "sale"
    PURCHASE = "purchase"
    UPGRADE = "upgrade"
    LAND = "land"


class AccountType(str, Enum):
    """User account types."""

    USER = "user"


class ItemType(IntEnum):
    """Tech Tree Item Type IDs."""

    EQUIPMENT = 13
    AVATAR = 14
    BUILDING_TOKEN = 18


class EpicBattleMissionId(IntEnum):
    """Epic Battle Mission IDs."""

    GHOMORAX_OF_THE_HIGHLANDS = 204
    NEIDRIA_OF_THE_HOARFROST = 364
    AOTROMOS_OF_THE_ABYSS = 0
    KING_OF_THE_TITANS = 0


class BoxCostType(int, Enum):
    """The type of item required to open a box.

    This corresponds to the "box_cost_type" in optionals_json.
    """

    BOX_COST_ITEM = 1
    BOX_COST_POINT = 2
    BOX_COST_BALANCE = 3


class ShowcaseFilterType(int, Enum):
    """Showcase filter types.

    Internal enum keys corresponding to the filters that can be applied
    to the showcase.

    These values are the values of the "showcase_filter_type" key in
    optionals_json.
    """

    REWARDS = 2
    CHESTS = 3
    CHARMS = 4
    STARRED = 6


class ShowcaseSortOrder(int, Enum):
    """Showcase sort orders."""

    RECENT = 0
    NAME = 1
    POWER = 2


class CollectionPackRarity(int, Enum):
    """KaW Internal Box Rarities.

    Used with the companion_packs.jet file.

    See: /ata/squid/core/models/tech_tree/CollectionPack.java
    """

    COMMON = 1
    RARE = 2
    SUPER = 3
    ULTRA = 4


@dataclass
class UserData:
    """Dataclass containing metadata for an account.

    Attributes:
        username: The username of the account.
        user_id: The user id of the account.
        access_token: The current OAuth access token for the account.
        refresh_token: The current OAuth refresh token for the account, initially seeded
                       to the value provided in the configuration file.
        gold: The amount of gold that the account has available.
        guild_name: The clan that the account is currently a member of.
        guild_id: The ID of the clan that the account is currently a member of.
        epic_battle_instance_id: If the account is a member of a clan, this field
                                 contains the instance ID of the active epic battle.
                                 If the account is not in a clan or there is no active
                                 epic battle, this value is None.
        event_items: The number of main legend event items held by this account.
        questline_ids: The questline_ids available to this account.
        collectable_competition_ids: A dictionary containing the IDs of any uncollected
                                     competition rewards.
        legends: The legends currently available to this account.
        land_masks: The current land masks for this account.
        buildings: A dictionary containing the world, location, level and ids of all
                   buildings owned by this account.
        explored_lands: A dictionary containing the locations of explored lands in each
                        world.
        open_lands: A dictionary containing the locations of open lands in each world.
        banner: The current banner message of the account.
        equipment: A list of equipment IDs that this account has equipped.
        health_crystals: The number of health crystals that the account has available.
        nobility: Current nobility count.
        ally_value: Total allies gold value.
        ally_count: Total allies count.
        home_guild_name: The name of the home guild for this account, defined in the
                         configuration file.
        last_applied: A dictionary of UNIX timestamps representing the last time this
                      account applied to a given clan.
        newsfeed_last_viewed: A UNIX timestamp representing the last time that this
                              account viewed its newsfeed.
        sleep_time_start: The time at which the account should start sleeping.
        sleep_time_end: The time at which the account should stop sleeping.
        questlines: The questlines available to this account.
        user_quests: The quests available to this account.
        inventory: The inventory of this account.
        event_ids: The IDs of the current events.
    """

    user_id: Optional[int] = None
    username: Optional[str] = None
    access_token: Optional[str] = None
    refresh_token: Optional[str] = None
    gold: Optional[int] = None
    guild_name: Optional[str] = None
    guild_id: Optional[int] = None
    epic_battle_instance_id: Optional[float] = None
    event_items: Optional[int] = None
    questline_ids: QuestlineIds = field(default_factory=list)
    collectable_competition_ids: CollectableCompetitionIds = field(default_factory=dict)
    land_masks: Dict[int, int] = field(default_factory=dict)
    buildings: Buildings = field(default_factory=dict)
    explored_lands: ExploredLands = field(default_factory=dict)
    open_lands: OpenLands = field(default_factory=dict)
    banner: Optional[str] = None
    equipment: Equipment = field(default_factory=list)
    osmon_plates: Optional[int] = None
    deepmine_plates: Optional[int] = None
    fatesands_plates: Optional[int] = None
    pallumen_plates: Optional[int] = None
    aqua: int = 0
    inferno: int = 0
    trader_tokens: Optional[int] = None
    health_crystals: Optional[int] = None
    nobility: Optional[int] = None
    ally_value: Optional[int] = None
    ally_count: Optional[int] = None
    home_guild_name: Optional[str] = None
    last_applied: Dict[str, float] = field(default_factory=dict)
    newsfeed_last_viewed: Optional[float] = None
    sleep_time_start: Optional[int] = None
    sleep_time_end: Optional[int] = None
    questlines: Dict[str, Any] = field(default_factory=dict)
    user_quests: Dict[str, Any] = field(default_factory=dict)
    inventory: Inventory = field(default_factory=dict)
    events_info: list[ModifiedEventInfo] = field(default_factory=list)


UserDataAttribute = Literal[
    "user_id",
    "username",
    "access_token",
    "refresh_token",
    "gold",
    "guild_name",
    "guild_id",
    "epic_battle_instance_id",
    "event_items",
    "questline_ids",
    "collectable_competition_ids",
    # "legends", TODO
    "land_masks",
    "buildings",
    "explored_lands",
    "open_lands",
    "banner",
    "equipment",
    "osmon_plates",
    "deepmine_plates",
    "fatesands_plates",
    "pallumen_plates",
    "aqua",
    "inferno",
    "trader_tokens",
    "health_crystals",
    "nobility",
    "ally_value",
    "ally_count",
    "home_guild_name",
    "last_applied",
    "newsfeed_last_viewed",
    "sleep_time_start",
    "sleep_time_end",
    "questlines",
    "user_quests",
    "inventory",
    "events_info",
]


# Mixins
# Example: UserBuildData = merge_dataclasses(BaseData, BuildDataMixin)  # noqa: ERA001
