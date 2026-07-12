# ruff: noqa
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel

from .login_model import UserItem


class RewardItemDetail(BaseModel):
    item_count: int
    reward_item_type: int
    send_guild_chat: bool
    reward_rarity: int


class GameUser(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[Any]
    class_id: int
    combined_stats: int
    guild_id: Optional[Any]


class BankAccount(BaseModel):
    game_id: int
    user_id: int
    balance: int
    pending_deposit_balance: int
    pending_withdraw_balance: int
    points: int
    pending_points: int
    vault: int
    version: int


class PlayerUpdates(BaseModel):
    offers_info: Optional[Any]
    game_user: GameUser
    user_items: Dict[str, List[UserItem]]
    user_item_updates: Optional[Any]
    user_buildings: Optional[Any]
    user_achievements: List[Any]
    user_land: Optional[Any]
    bank_account: BankAccount
    clan_stats: Optional[Any]
    guild_info: Optional[Any]
    last_regen: Optional[Any]
    server_time: Optional[Any]
    couple_info: Optional[Any]
    events_info: Optional[Any]
    events_progress: List[Any]
    uncollected_rewards_count: Optional[Any]
    user_timer_boxes: Optional[Any]
    user_timer_pets: Optional[Any]
    user_companions: List[Any]
    user_companion_skins: List[Any]
    unread_items: Optional[Any]
    pinned_items: Optional[Any]
    user_timer_box_individual: Optional[Any]
    user_video_ad_remaining_watch_counts: Optional[Any]
    room_information: Optional[Any]
    rewarded_video_placements: Optional[Any]


class OpenBoxModel(BaseModel):
    reward_items: List[Tuple[int, RewardItemDetail]]
    player_updates: PlayerUpdates
    reward_companions: List[Any]
    reward_companion_skins: List[Any]
