# ruff: noqa
"""Extract values from API responses."""
import json
from itertools import chain
from pathlib import Path
from typing import Any, Callable, Dict, List, Literal, Tuple, TypedDict

from ..structs import (
    JSONType,
    QuestlineIds,
    Buildings,
    BuildingData,
    Equipment,
    CollectableCompetitionIds,
    ExploredLands,
    OpenLands,
    ModifiedEventInfo,
)
from ..tech_tree import TechTree, tech_tree_path
from .ids import Items

BUILDINGS_JET_PATH = Path(__file__).parent.parent / "jet" / "buildings.jet"


def get_event_items(raw: JSONType) -> int:
    collection_item_id = None
    for x in raw["questlines"]:
        if "requirements_json" in raw["questlines"][x]:
            if raw["questlines"][x]["requirements_json"] is not None:
                requirements = json.loads(raw["questlines"][x]["requirements_json"])
                if "user_items" in requirements and "ge" in requirements["user_items"]:
                    quests = raw["questlines"][x]["quests"]
                    for quest in quests:
                        if quests[quest]["questlinks"]:
                            collection_item_id = int(
                                requirements["user_items"]["ge"][0]
                            )

    if not collection_item_id:
        raise KeyError

    for event in raw["events_info"]:
        if event["item_id"] == collection_item_id or "Black Friday" in event["name"]:
            current_event_id = event["id"]
            break
    else:
        raise KeyError

    for event in raw["events_progress"]:
        if event["event_id"] == current_event_id:
            event_items = event["user_item_count"]
            break
    else:
        raise KeyError

    return int(event_items)


def get_questline_ids(raw: JSONType) -> QuestlineIds:
    questline_ids: QuestlineIds = []

    for x in raw["questlines"]:
        if "requirements_json" not in raw["questlines"][x]:
            continue
        if raw["questlines"][x]["requirements_json"] is not None:
            reqs = json.loads(raw["questlines"][x]["requirements_json"])

            if "user_items" in reqs and "ge" in reqs["user_items"]:
                questline_ids.append(int(x))

    return list(set(questline_ids))


def _get_plates(raw: JSONType, plate_id: int) -> int:
    for item in raw["user_items"]["18"]:
        if item["id"] == plate_id:
            return int(item["count"])
    return 0


def get_osmon_plates(raw: JSONType) -> int:
    return _get_plates(raw, Items.OSMON_PLATE.value)


def get_deepmine_plates(raw: JSONType) -> int:
    return _get_plates(raw, Items.DEEPMINE_PLATE.value)


def get_fatesands_plates(raw: JSONType) -> int:
    return _get_plates(raw, Items.FATESANDS_PLATE.value)


def get_pallumen_plates(raw: JSONType) -> int:
    return _get_plates(raw, Items.PALLUMEN_PLATE.value)


def get_trader_tokens(raw: JSONType) -> int:
    for item in raw["user_items"]["12"]:
        if item["id"] == Items.TRADER_TOKENS.value:
            return int(item["count"])
    return 0


def get_health_crystals(raw: JSONType) -> int:
    for item in raw["user_items"]["7"]:
        if item["id"] == Items.HEALTH_CRYSTAL.value:
            return int(item["count"])
    return 0


def get_inferno(raw: JSONType) -> int:
    for item in raw["user_items"]["9"]:
        if item["id"] == Items.INFERNO.value:
            return int(item["count"])
    return 0


def get_aqua(raw: JSONType) -> int:
    for item in raw["user_items"]["9"]:
        if item["id"] == Items.AQUA.value:
            return int(item["count"])
    return 0


def get_seal_of_the_damned(raw: JSONType) -> int:
    for item in raw["user_items"]["3"]:
        if item["id"] == Items.SEAL_OF_THE_DAMNED.value:
            return int(item["count"])
    return 0


def get_silver_bars(raw: JSONType) -> int:
    for item in raw["user_items"]["9"]:
        if item["id"] == Items.SILVER_BARS.value:
            return int(item["count"])
    return 0


def get_gold_bars(raw: JSONType) -> int:
    for item in raw["user_items"]["9"]:
        if item["id"] == Items.GOLD_BARS.value:
            return int(item["count"])
    return 0


def get_buildings(raw: JSONType) -> Buildings:
    buildings: Buildings = {}

    for building in raw["user_buildings"]:
        world = building["world"]
        location = building["location"]
        world_buildings = buildings.setdefault(world, {})
        world_buildings[location] = {"id": building["id"], "level": building["level"]}
    return buildings


def get_equipment(raw: JSONType) -> Equipment:
    """Fetch a list of all *equipped* equipment.

    Note: Equipped equipment has location != 0.
    """
    equipment: Equipment = []

    if "13" in raw["user_items"]:
        for item in raw["user_items"]["13"]:
            if item["location"]:
                equipment.append(item["id"])
    return equipment


class EquipmentWithStats(TypedDict):
    id: int
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    location: int


def get_equipment_with_stats(raw: JSONType) -> list[EquipmentWithStats]:
    """Fetch a list of all equipment owned by the user including its stats."""
    if "13" not in raw["user_items"]:
        return []
    if not tech_tree_path:
        # Equipment stats come from the local TechTree; without it, skip them.
        return []
    equipment_ids = [item["id"] for item in raw["user_items"]["13"]]
    locations = {int(item["id"]): item["location"] for item in raw["user_items"]["13"]}

    tree = TechTree(tech_tree_path)
    equipment: list[EquipmentWithStats] = []

    counterunits = tree.get_counterunits(equipment_ids)
    for counterunit in counterunits:
        equipment.append(
            {
                "attack": counterunit and counterunit.optionals_json.attack,
                "defense": counterunit and counterunit.optionals_json.defense,
                "spy_attack": counterunit and counterunit.optionals_json.spy_attack,
                "spy_defense": counterunit and counterunit.optionals_json.spy_defense,
                "id": counterunit and counterunit.id,
                "percentage": counterunit and counterunit.optionals_json.is_percentage,
                "location": locations[counterunit.id],
            }
        )
    return equipment


def get_collectable_competition_ids(raw: JSONType) -> CollectableCompetitionIds:
    collectable_competition_ids: CollectableCompetitionIds = {}

    for x in raw["competition_state"]["competition_progresses"]:
        competition_id = raw["competition_state"]["competition_progresses"][x][
            "competition_instance_id"
        ]
        if raw["competition_state"]["competition_progresses"][x]["uncollected_levels"]:
            collectable_competition_ids[competition_id] = []
            for level in raw["competition_state"]["competition_progresses"][x][
                "uncollected_levels"
            ]:
                collectable_competition_ids[competition_id].append(level)
    return collectable_competition_ids


def get_explored_lands(raw: JSONType) -> ExploredLands:
    """Parse land masks into a dictionary containing explored lands by world.

    A land mask is a 25 bit long bitmap representation of the world, where each
    1 bit is an explored land. To make this more consumable, we can determine the
    location of each 1 bit and map that into a lands location.

    A lands location is given as: 2**(n - 1)

    Where n is the lands number in the sequence {1, 2, ..., 25}.

    Returns:
        dict: Dictionary of explored lands by world.
    """
    lands: List[int]
    explored_lands: ExploredLands = {}

    for world, mask in raw["user_land"]["land_masks"].items():
        lands = []
        land = 1
        while mask:
            if mask & 1:
                lands.append(2 ** (land - 1))
            land += 1
            mask >>= 1
        explored_lands[int(world)] = lands
    return explored_lands


def get_open_lands(raw: JSONType) -> OpenLands:
    """Return a lookup table containing locations of open lands.

    Open lands are lands that are explored but do not have buildings.
    Open lands are computed by taking the complement of the set containing
    the intersection of explored lands and buildings constructed.

    Args:
    ----
        _json (dict): Login OAuth response. Required for compatibility with the
                    post-login hooks.

    Returns:
    -------
        dict: Dictionary of open lands by world.
    """
    explored_lands = get_explored_lands(raw)
    buildings = get_buildings(raw)

    open_lands: OpenLands = {}

    for world, lands in explored_lands.items():
        if world not in buildings:
            open_locations = lands
        else:
            explored_locations = set(lands)
            building_locations = set(buildings[world].keys())
            open_locations = list(explored_locations - building_locations)
        open_lands[world] = sorted(open_locations)
    return open_lands


def get_modified_event_info(raw: JSONType) -> list[ModifiedEventInfo]:
    """Get modified event information.

    Args:
        raw (JSONType): The raw OAuth JSON response.

    Returns:
        list[ModifiedEventInfo]: A list of modified event information.
    """
    modified_event_info: list[ModifiedEventInfo] = []

    for event in raw["events_info"]:
        modified_event_info.append(
            ModifiedEventInfo(
                id=event["id"],
                name=event["name"],
                item_id=event["item_id"],
                details=event["details"],
                start_date=event["start_date"],
                end_date=event["end_date"],
                clean_up_date=event["clean_up_date"],
            )
        )

    return modified_event_info


class BuildingStats(TypedDict):
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int


def load_buildings_datafile() -> Any:
    """Load the buildings.jet datafile."""
    with Path.open(BUILDINGS_JET_PATH, "r") as f:
        return json.load(f)


def get_raw_stats_from_dict(buildings: Buildings, data: Any) -> BuildingStats:
    """Produce aggregated building stats from a dictionary of individual buildings.

    Returns:
        BuildingStats: The raw stats of a users buildings.
    """
    # Initialize stats.
    stats: BuildingStats = {
        "attack": 0,
        "defense": 0,
        "spy_attack": 0,
        "spy_defense": 0,
    }

    def _find_building(building_id: int, building_level: int) -> dict[str, Any]:
        for building in data:
            if building["id"] == building_id:
                return building["stats"][str(building_level)]
        return {}

    all_user_buildings = chain.from_iterable(
        world_data.values() for world_data in buildings.values()
    )

    for building in all_user_buildings:
        match = _find_building(building["id"], building["level"])
        units = match["unit_cap"]
        stats["attack"] += match["unit_attack"] * units
        stats["defense"] += match["unit_defense"] * units
        stats["spy_attack"] += match["unit_spy_attack"] * units
        stats["spy_defense"] += match["unit_spy_defense"] * units

    return stats


def get_building_attack_stats(raw: JSONType) -> int:
    """Get the bonus to ally stats for a user.

    Returns:
        int: The attack stats from buildings.
    """
    buildings = get_buildings(raw)
    dataset = load_buildings_datafile()
    raw_stats = get_raw_stats_from_dict(buildings, dataset)

    return int(raw_stats["attack"] * 0.02)


def get_building_defense_stats(raw: JSONType) -> int:
    """Get the bonus to ally defense stats for a user.

    Returns:
        int: The attack stats from buildings.
    """
    buildings = get_buildings(raw)
    dataset = load_buildings_datafile()
    raw_stats = get_raw_stats_from_dict(buildings, dataset)

    return int(raw_stats["defense"] * 0.02)


def get_building_spy_attack_stats(raw: JSONType) -> int:
    """Get the bonus to ally spy attack stats for a user.

    Returns:
        int: The attack stats from buildings.
    """
    buildings = get_buildings(raw)
    dataset = load_buildings_datafile()
    raw_stats = get_raw_stats_from_dict(buildings, dataset)

    return int(raw_stats["spy_attack"] * 0.02)


def get_building_spy_defense_stats(raw: JSONType) -> int:
    """Get the bonus to ally spy defense stats for a user.

    Returns:
        int: The attack stats from buildings.
    """
    buildings = get_buildings(raw)
    dataset = load_buildings_datafile()
    raw_stats = get_raw_stats_from_dict(buildings, dataset)

    return int(raw_stats["spy_defense"] * 0.02)


def get_combined_stats(raw: JSONType) -> int:
    """Get the bonus to ally stats for a user.

    Returns:
        int: The attack stats from buildings.
    """
    buildings = get_buildings(raw)
    dataset = load_buildings_datafile()
    raw_stats = get_raw_stats_from_dict(buildings, dataset)

    return (
        int(raw_stats["attack"] * 0.02)
        + int(raw_stats["defense"] * 0.02)
        + int(raw_stats["spy_attack"] * 0.02)
        + int(raw_stats["spy_defense"] * 0.02)
    )


def get_build(
    raw: JSONType,
) -> Literal["attack", "spy", "balanced", "thybrid", "shybrid", "unknown"]:
    """Get an accounts build."""
    buildings = get_buildings(raw)
    dataset = load_buildings_datafile()
    raw_stats = get_raw_stats_from_dict(buildings, dataset)

    a, d, sa, sd = (
        raw_stats["attack"],
        raw_stats["defense"],
        raw_stats["spy_attack"],
        raw_stats["spy_defense"],
    )

    if a + d + sa + sd > 0:
        troops_ratio = (a + d) / (a + d + sa + sd)

        # Attack Build
        if troops_ratio >= 0.8:
            return "attack"

        # Spy Build
        elif troops_ratio <= 0.2:
            return "spy"

        # Balanced Hybrid
        elif 0.4 <= troops_ratio <= 0.6:
            return "balanced"

        # Troop-Heavy Hybrid
        elif 0.6 < troops_ratio < 0.8:
            return "thybrid"

        # Spy-Heavy Hybrid
        elif 0.2 < troops_ratio < 0.4:
            return "shybrid"

    return "unknown"


CallableRoutine = Callable[[JSONType], Any]
PathTuple = Tuple[str, ...]
Fields = Dict[str, PathTuple | None | CallableRoutine]

FIELDS: Fields = {
    "user_id": ("game_user", "user_id"),
    "username": ("game_user", "username"),
    "access_token": ("access_token",),
    "refresh_token": ("refresh_token",),
    "gold": ("bank_account", "balance"),
    "guild_name": ("guild_info", "guild_name"),
    "guild_id": ("guild_info", "guild_id"),
    "epic_battle_instance_id": ("guild_info", "instance_id"),
    "event_items": get_event_items,
    "questline_ids": get_questline_ids,
    "collectable_competition_ids": get_collectable_competition_ids,
    "land_masks": ("user_land", "land_masks"),
    "buildings": get_buildings,
    "explored_lands": get_explored_lands,
    "open_lands": get_open_lands,
    "showcase": None,
    "banner": None,
    "equipment": get_equipment,
    "equipment_with_stats": get_equipment_with_stats,
    "osmon_plates": get_osmon_plates,
    "deepmine_plates": get_deepmine_plates,
    "fatesands_plates": get_fatesands_plates,
    "pallumen_plates": get_pallumen_plates,
    "aqua": get_aqua,
    "inferno": get_inferno,
    "trader_tokens": get_trader_tokens,
    "health_crystals": get_health_crystals,
    "nobility": None,
    "seal_of_the_damned": get_seal_of_the_damned,
    "silver_bars": get_silver_bars,
    "gold_bars": get_gold_bars,
    "ally_value": ("clan_stats", "total_cost"),
    "ally_count": ("clan_stats", "count"),
    "ally_attack": ("clan_stats", "attack"),
    "ally_defense": ("clan_stats", "spy_attack"),
    "ally_spy_defense": ("clan_stats", "spy_defense"),
    "combined_stats": get_combined_stats,
    "attack_stats": get_building_attack_stats,
    "defense_stats": get_building_defense_stats,
    "spy_attack_stats": get_building_spy_attack_stats,
    "spy_defense_stats": get_building_spy_defense_stats,
    "build": get_build,
    "questlines": ("questlines",),
    "user_quests": ("user_quests",),
    "inventory": ("user_items",),
    "events_info": get_modified_event_info,
}


def get_field_value(raw: JSONType, path: Tuple[str, ...]) -> Any:
    curr = raw
    for key_ in path:
        curr = curr[key_]
    return curr


def parse(raw: JSONType) -> JSONType:
    """Attempts to parse values from the JSON component of responses.

    Note: Will NOT update stored values unless parsing for that value was successful.
    """
    vals: JSONType = {}

    for field, routine in FIELDS.items():
        if not routine:
            continue
        try:
            if callable(routine):
                value = routine(raw)
            else:
                value = get_field_value(raw, routine)
        except (KeyError, NameError, TypeError):
            continue
        vals[field] = value
    return vals
