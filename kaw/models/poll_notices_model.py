# ruff: noqa
from pydantic import BaseModel
from typing import Dict, List, Optional, Any

from .login_model import (
    BankAccount,
    ClanStats,
    EventInfo,
    EventsProgress,
    GameUser,
    UnreadItem,
    UserAchievement,
    UserBuilding,
    UserLand,
    UserItem,
)


class NoticeData(BaseModel):
    instance_id: Optional[int] = None
    message: str
    update_group_info: Optional[bool] = None
    sub_type: Optional[int] = None
    group_mission_id: Optional[int] = None
    group_avatar_id: Optional[Any] = None
    update_bank: Optional[bool] = None
    update_item_types: Optional[Any] = None
    update_event_ids: Optional[Any] = None


class Notice(BaseModel):
    id: int
    type: int
    data: NoticeData | str  # Might be a string: "New rewards in your inbox!"
    timestamp: int
    category: int


class GuildInfo(BaseModel):
    guild_name: Optional[str] = None
    guild_id: Optional[int] = None
    event_id: Optional[int] = None
    event_type: Optional[int] = None
    event_state: Optional[int] = None
    event_state_start: Optional[int] = None
    event_state_end: Optional[int] = None
    war_id: Optional[Any] = None
    war_state: Optional[Any] = None
    war_state_start: Optional[Any] = None
    war_state_end: Optional[Any] = None
    instance_id: Optional[int] = None
    instance_state: Optional[int] = None
    instance_state_start: Optional[int] = None
    instance_state_end: Optional[int] = None
    instance_group_mission_id: Optional[int] = None
    instance_group_mission_type: Optional[int] = None
    active_guild_war_round_status: Optional[Any] = None
    happy_hours: List[Any]
    guild_avatar_id: Optional[Any] = None
    role: Optional[int] = None
    permanent_member_guilds: List[Any]


class PlayerPacket(BaseModel):
    offers_info: Optional[Any] = None
    game_user: Optional[GameUser] = None
    user_items: Optional[Dict[str, List[UserItem]]] = None
    user_item_updates: Optional[Any] = None
    user_buildings: Optional[List[UserBuilding]] = None
    user_achievements: Optional[List[UserAchievement]] = None
    user_land: Optional[UserLand] = None
    bank_account: Optional[BankAccount] = None
    clan_stats: Optional[ClanStats] = None
    guild_info: Optional[GuildInfo]
    last_regen: Optional[int] = None
    server_time: Optional[float] = None
    couple_info: Optional[Any] = None
    events_info: Optional[List[EventInfo]] = None
    events_progress: Optional[List[EventsProgress]] = None
    uncollected_rewards_count: Optional[int] = None
    user_timer_boxes: Optional[List[Any]] = None
    user_timer_pets: Optional[List[Any]] = None
    user_companions: Optional[List[Any]] = None
    user_companion_skins: Optional[List[Any]] = None
    unread_items: Optional[List[UnreadItem]] = None
    pinned_items: Optional[List[Any]] = None
    user_timer_box_individual: Optional[Any] = None
    user_video_ad_remaining_watch_counts: Optional[Dict[str, int]] = None
    room_information: Optional[Any] = None
    group_invitations_unread_count: Optional[Any] = None


class PollNoticesModel(BaseModel):
    notices: List[Notice]
    player_packet: PlayerPacket
