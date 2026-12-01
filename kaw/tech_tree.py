"""Simple API for accessing the TechTree."""

import json
import os
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Annotated, Any, Dict, List, Optional, Set, Union

from pydantic import BaseModel, BeforeValidator, ConfigDict, Field

from kaw.structs import ItemType

from .config import settings
from .models.login_model import NewItem

tech_tree_path = settings.config.config.tech_tree


class InputItem(BaseModel):
    count: int
    item_id: int


class Conversion(BaseModel):
    output_count: int
    input_items: list[InputItem]


class Deconstruct(BaseModel):
    # Define Deconstruct model if needed
    pass


class Restriction(BaseModel):
    # Define Restriction model if needed
    pass


class TransientType(BaseModel):
    # Define TransientType model if needed
    pass


class TransientData(BaseModel):
    # Define TransientData model if needed
    pass


class ConversionLookup(BaseModel):
    conversion_id: int
    item_id: int


class OptionalsJson(BaseModel):
    """Possible values of the 'optionals_json' column.

    Ported from: /ata/squid/core/models/tech_tree/Item.java
    """

    active: Optional[bool] = None
    active_end_date: Optional[int] = None
    active_start_date: Optional[int] = None
    applicable_actions: Optional[int] = 0
    asset_name: Optional[str] = None
    attack: float = 0
    base_id: Optional[int] = None
    base_max_count: Optional[int] = None
    box_cost_amount: Optional[int] = None
    box_cost_item_id: Optional[int] = None
    box_cost_type: Optional[int] = None
    box_ids: Optional[List[int]] = None
    clan_slot: Optional[int] = None
    class_description: Optional[str] = None
    collection_pack_id: Optional[int] = None
    conversion_map: Optional[Dict[str, Conversion]] = None
    cost: Optional[int] = None
    cost_per_count: Optional[List[int]] = None
    daily_limit: Optional[int] = None
    deconstruct: Optional[Deconstruct] = None
    default_conversion_id: Optional[int] = None
    defense: float = 0
    description: Optional[str] = None
    eb_quest_restrictions: Optional[List[int]] = None
    event_progress_item: Optional[bool] = None
    gift: Optional[bool] = None
    has_combination_map: bool = False
    highlight_text: Optional[str] = None
    id: Optional[int] = None
    is_percentage: Optional[bool] = Field(None, alias="percentage")
    is_player_choice_box: Optional[bool] = None
    level: Optional[int] = None
    lifetime: Optional[int] = None
    max_count: Optional[int] = None
    media_path: Optional[str] = None
    name: Optional[str] = None
    plunder: Optional[float] = 0.0
    points_cost: Optional[int] = None
    prize_reward_token_bonus_percentage: Optional[int] = None
    pve_plunder: Optional[float] = None
    pvp_plunder: Optional[float] = None
    recipe_part: Optional[List[int]] = None
    recommended: bool = False
    regift: Optional[bool] = None
    relationship_only: bool = False
    restrictions: Optional[List[Restriction]] = None
    showcase_filter_type: Optional[int] = None
    sort_date: Optional[int] = None
    sort_rank: Optional[int] = None
    sort_type: Optional[int] = None
    speedup_duration: Optional[int] = None
    speedup_type: Optional[List[int]] = None
    spy_attack: float = 0
    spy_defense: float = 0
    sticker_names: Optional[List[str]] = None
    store_quest_restrictions: Optional[List[int]] = None
    timer_box_duration: Optional[int] = None
    tint: Optional[str] = None
    tradeable: Optional[bool] = None
    transient_effects: Optional[Set[TransientType]] = None
    transient_effects_data: Optional[Dict[str, TransientData]] = None
    transmute_from_id: Optional[int] = None
    transmute_to_id: Optional[int] = None
    type: Optional[int] = None
    type_text: Optional[str] = None
    unlock_achievement_id: Optional[int] = None
    unlock_achievement_level: Optional[int] = None
    upgrade_map: Optional[Dict[str, ConversionLookup]] = None

    # Allow fields to also be populated by their alias.
    model_config = ConfigDict(populate_by_name=True)

    def total_stats(self) -> int:
        """Return the summed item stats of this item."""
        return self.attack + self.defense + self.spy_attack + self.spy_defense


class CounterUnit(BaseModel):
    """A counterunit row."""

    active: int
    base_id: int | None
    cost: int
    description: str
    gift: int
    id: int
    max_count: int
    name: str
    optionals_json: Annotated[OptionalsJson, BeforeValidator(lambda x: json.loads(x))]
    points_cost: int
    sort_date: int
    sort_type: int
    type: int

    def total_stats(self) -> int:
        """Return the summed item stats of this item."""
        return self.optionals_json.total_stats()

    def is_equipment(self) -> bool:
        """Return True if this item is Equipment, False otherwise."""
        return self.type == ItemType.EQUIPMENT


def dict_factory(cursor, row) -> dict[str, Any]:
    """Return queries as key: value pairs."""
    fields = [column[0] for column in cursor.description]
    return dict(zip(fields, row))


class TechTree:
    """Simple operations on KaW's TechTree."""

    def __init__(self, path: str | os.PathLike[str] | None) -> None:
        self.path = path

    def setup_connection(self, conn: sqlite3.Connection) -> sqlite3.Connection:
        """Prepare the connection."""
        conn.row_factory = dict_factory
        return conn

    def connect(
        self,
        path: Optional[Union[str, os.PathLike[str]]] = None,
    ) -> sqlite3.Connection:
        """Initialize the database.

        Args:
            path: The path to the database.
        """
        if not path:
            path = self.path or settings.config.config.tech_tree
        if not path:
            raise ValueError(
                "No TechTree database configured. Set 'tech_tree' in your settings "
                "file to the path of TechTree.sqlite.",
            )
        if isinstance(path, os.PathLike):
            path = os.fspath(path)
        filename = Path(path)
        # autocommit was changed to False in Python 3.12.
        conn = sqlite3.connect(filename, autocommit=True)
        return self.setup_connection(conn)

    def get_counterunit(self, item_id: int) -> CounterUnit | None:
        """Fetch an item from the database by ID.

        Args:
            item_id: The ID of the item.

        Returns:
            Item: The item object.
        """
        with closing(self.connect()) as conn:
            res = conn.execute(
                "SELECT * FROM counterunit WHERE id = ?",
                (item_id,),
            )
            vals = res.fetchone()
            return CounterUnit.model_validate(vals) if vals else None

    def get_counterunits(self, item_ids: list[int]) -> list[CounterUnit]:
        """Fetch multiple items from the database by ID.

        Args:
            item_ids: A list of item IDs.

        Returns:
            list: A list of item objects.
        """
        with closing(self.connect()) as conn:
            qs = ", ".join("?" * len(item_ids))
            res = conn.execute(
                f"SELECT * FROM counterunit WHERE id in ({qs})",
                item_ids,
            )
            vals = res.fetchall()
            return [CounterUnit.model_validate(x) for x in vals] if vals else []

    def get_counterunit_by_level(self, base_id: int, level: int) -> CounterUnit | None:
        """Fetch an item from the database by level.

        Args:
            base_id: The base ID of the item.
            level: The level of the item to search for.

        Returns:
            Item: The item object or None if no matching item was found.
        """
        param = f'%"level":{level},%'
        param2 = f'%"level": {level},%'

        with closing(self.connect()) as conn:
            res = conn.execute(
                """
                select * from counterunit
                where base_id=? and (optionals_json like ? or optionals_json like ?)
                """,
                (base_id, param, param2),
            )
            vals = res.fetchone()
            return CounterUnit.model_validate(vals) if vals else None

    def create_counterunit(
        self,
        active: int,
        base_id: int | None,
        cost: int,
        description: str,
        gift: int,
        id: int,
        max_count: int,
        name: str,
        optionals_json: str,
        points_cost: int,
        sort_date: int,
        sort_type: int,
        type: int,
    ):
        query = """
        INSERT INTO counterunit (
            active, base_id, cost, description, gift, id, max_count, name,
            optionals_json, points_cost, sort_date, sort_type, type
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        values = (
            active,
            base_id,
            cost,
            description,
            gift,
            id,
            max_count,
            name,
            optionals_json,
            points_cost,
            sort_date,
            sort_type,
            type,
        )

        with closing(self.connect()) as conn:
            conn.execute(query, values)

    def create_counterunit_from_model(self, model: NewItem, optionals: str) -> None:
        """Insert a counterunit row from a NewItem.

        # TODO: Write adapter/converter to handle this.

        Args:
            model: The NewItem model to insert.
            optionals: The optionals JSON string.
        """
        if not isinstance(optionals, str) or not json.loads(optionals):
            raise TypeError("optionals must be a JSON string.")

        self.create_counterunit(
            int(model.active),
            model.base_id,
            model.cost,
            model.description,
            int(model.gift),
            model.id,
            model.max_count,
            model.name,
            optionals,
            model.points_cost,
            model.sort_date,
            model.sort_type,
            model.type,
        )
