# ruff: noqa
from typing import Any, List, Optional

from pydantic import BaseModel

from .user_item_update import UserItemUpdate


class PlayerPacket(BaseModel):
    offers_info: Optional[Any] = None
    game_user: Optional[Any] = None
    user_items: Optional[Any] = None
    user_item_updates: List[UserItemUpdate]
    user_buildings: Optional[Any] = None
    user_achievements: Optional[Any] = None
    user_land: Optional[Any] = None
    bank_account: Optional[Any] = None
    clan_stats: Optional[Any] = None
    guild_info: Optional[Any] = None
    last_regen: Optional[Any] = None
    server_time: Optional[Any] = None
    couple_info: Optional[Any] = None
    events_info: Optional[Any] = None
    events_progress: Optional[Any] = None
    uncollected_rewards_count: Optional[Any] = None
    user_timer_boxes: Optional[Any] = None
    user_timer_pets: Optional[Any] = None
    user_companions: Optional[Any] = None
    user_companion_skins: Optional[Any] = None
    unread_items: Optional[Any] = None
    pinned_items: Optional[Any] = None
    user_timer_box_individual: Optional[Any] = None
    user_video_ad_remaining_watch_counts: Optional[Any] = None
    room_information: Optional[Any] = None
    rewarded_video_placements: Optional[Any] = None
