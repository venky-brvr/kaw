# ruff: noqa
from typing import Any, List, Optional, Dict

from pydantic import BaseModel, Field

from .get_guild_model import GuildInfo


class MeterStat(BaseModel):
    name: str
    changed: int
    current: int
    max: int
    hint: str
    type: int
    action_type: int
    influence_type: int
    layer: int
    action: Optional[str] = None
    item_restrictions: Optional[List[int]] = Field(default_factory=list)
    properties: Optional[Dict[str, Any]] = None


class MeterProgress(BaseModel):
    name: str
    changed: int
    current: int
    max: int
    hint: str
    type: int
    action_type: int
    influence_type: int
    layer: int
    action: Optional[str] = None
    item_restrictions: Optional[List[int]] = Field(default_factory=list)
    properties: Optional[Dict[str, Any]] = None


class Meters(BaseModel):
    health: MeterStat
    stats: Optional[List[MeterStat]] = Field(default_factory=list)
    progress: Optional[List[MeterProgress]] = Field(default_factory=list)


class InstanceTargetPacket(BaseModel):
    name: str
    status: str
    hint: str
    completion_story: str
    active: bool
    next_regen: Optional[int] = None
    meters: Meters


class UserBuilding(BaseModel):
    world: int
    location: int
    id: int
    level: int
    unit_count: int


class BankAccount(BaseModel):
    balance: int
    points: int
    vault: int


class Achievement(BaseModel):
    id: int
    level: int
    last_updated: float


class PlayerPacket(BaseModel):
    bank_account: Optional[BankAccount] = None
    offers_info: Optional[str] = None
    game_user: Optional[str] = None
    user_items: Optional[str] = None
    user_item_updates: Optional[Any] = None
    user_buildings: Optional[List[UserBuilding]] = Field(default_factory=list)
    user_achievements: Optional[List[Achievement]] = None
    user_land: Optional[str] = None
    clan_stats: Optional[str] = None
    guild_info: Optional[GuildInfo] = None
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


class EpicBattleFightModel(BaseModel):
    won: bool
    story: str
    units_lost: int
    unit_attack_lost: int
    unit_spy_attack_lost: int
    player_packet: PlayerPacket
    action_performed: bool
    instance_target_packet: InstanceTargetPacket
    winnings: Optional[int] = None
    clan_winnings: Optional[int] = None
    used_item_id_list: Optional[List[int]] = Field(default_factory=list)
    transient_item_map: Optional[Dict[str, Any]] = Field(default_factory=dict)
    target_info: Optional[str] = None
    effective_item_id_list: Optional[List[int]] = Field(default_factory=list)
    item_update_list: Optional[List[str]] = Field(default_factory=list)
