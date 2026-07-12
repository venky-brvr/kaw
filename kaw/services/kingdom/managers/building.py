import json
from itertools import chain
from pathlib import Path
from typing import Any, TypedDict

from kaw import User
from kaw.structs import Buildings

from .manager import Manager

BUILDINGS_JET = Path(__file__).parent.parent.parent.parent / "jet/buildings.jet"


class BuildingStats(TypedDict):
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int


class BuildingManager(Manager):
    """Handles building actions."""

    def __init__(
        self,
        user: User,
    ) -> None:
        super().__init__(user)

        # Load the buildings.jet file.
        self.data = self.load_buildings_datafile()

    def load_buildings_datafile(self) -> Any:
        """Load the buildings.jet datafile."""
        with Path.open(BUILDINGS_JET, "r") as f:
            return json.load(f)

    def get_raw_stats_from_dict(self, buildings: Buildings) -> BuildingStats:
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
            for building in self.data:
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

    def get_raw_stats(self) -> BuildingStats:
        """Get a users raw building stats.

        Returns:
            BuildingStats: The raw stats of a users buildings.
        """
        return self.get_raw_stats_from_dict(self.user.data.buildings)

    def get_stats(self) -> BuildingStats:
        """Get the bonus to ally stats for a user.

        Returns:
            BuildingStats: The bonus stats from buildings.
        """
        raw_stats = self.get_raw_stats()
        return {
            "attack": int(raw_stats["attack"] * 0.02),
            "defense": int(raw_stats["defense"] * 0.02),
            "spy_attack": int(raw_stats["spy_attack"] * 0.02),
            "spy_defense": int(raw_stats["spy_defense"] * 0.02),
        }

    def go(self) -> None:
        """None."""
        return
