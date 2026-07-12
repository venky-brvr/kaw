# ruff: noqa
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class UserBuilding(BaseModel):
    world: int
    location: int
    id: int
    level: int
    unit_count: int


class PlayerPacket(BaseModel):
    bank_account: BankAccount
    user_buildings: List[UserBuilding]
    offers_info: Optional[str] = None
    game_user: Optional[str] = None
    user_items: Optional[str] = None
    user_item_updates: Optional[Any] = None
    user_achievements: Optional[str] = None
    user_land: Optional[str] = None
    clan_stats: Optional[str] = None
    guild_info: Optional[str] = None
    last_regen: Optional[str] = None
    server_time: Optional[str] = None
    couple_info: Optional[str] = None
    events_info: Optional[str] = None
    events_progress: Optional[str] = None
    uncollected_rewards_count: Optional[str] = None
    user_timer_boxes: Optional[str] = None
    user_timer_pets: Optional[str] = None
    user_companions: Optional[str] = None
    user_companion_skins: Optional[str] = None
    unread_items: Optional[str] = None
    pinned_items: Optional[str] = None
    user_timer_box_individual: Optional[str] = None
    user_video_ad_remaining_watch_counts: Optional[str] = None


class FightModel(BaseModel):
    won: bool
    story: str
    units_lost: int
    unit_attack_lost: int
    unit_spy_attack_lost: int
    defender_id: int
    defender_units_lost: int
    player_packet: PlayerPacket
    winnings: int
    clan_winnings: int
    used_item_id_list: Optional[List[int]] = Field(default_factory=list)
    effective_item_id_list: Optional[List[int]] = Field(default_factory=list)
    transient_item_map: Optional[Dict[str, Any]] = Field(default_factory=dict)
    war_tax: Optional[int] = None
