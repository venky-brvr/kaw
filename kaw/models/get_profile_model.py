# ruff: noqa
from typing import List, Optional, Dict, Any
from pydantic import BaseModel


class User(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int]
    class_id: int
    combined_stats: int
    guild_id: Optional[int]


class Achievement(BaseModel):
    id: int
    level: int
    last_updated: float


class ClanBonus(BaseModel):
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    plunder: int


class GuildUserInfo(BaseModel):
    guild_name: str
    guild_id: int
    role: int
    title: Optional[str | None] = None
    guild_avatar_id: Optional[int]


class Item(BaseModel):
    id: int
    count: int
    expire_date: Optional[int]
    world: int
    location: int
    last_modified: Optional[int]


class PinnedItem(BaseModel):
    user_id: int
    counter_unit_id: int
    level: int
    active: bool


class GetProfileModel(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int]
    class_id: int
    combined_stats: int
    guild_id: Optional[int]
    fights_won: int
    fights_lost: int
    steals_won: int
    steals_lost: int
    scouts_won: int
    scouts_lost: int
    missions_completed: int
    clan_members: List[User]
    clan_member_count: int
    clan_members_visible: bool
    owner: Optional[User] = None
    owner_visible: bool
    value: int
    difficulty: int
    clan_bonus: ClanBonus
    achievements: List[Achievement]
    comments_blocked: bool
    superpower_item_id_list: List[int]
    guild_user_info: Optional[GuildUserInfo] = None
    status_message: str
    relationship: int
    recent_gifts: List[Any]
    showcase: List[Item]
    showcase_filter: int
    showcase_sort: int
    showcase_sort_order_increasing: bool
    location: str
    bio: str
    is_online: int
    follower_count: Optional[int]
    friend_count: Optional[int]
    guild_comments_blocked: Optional[int]
    party: Optional[int]
    equipped_items: List[Item]
    partner_id: Optional[int]
    partner_username: Optional[str]
    is_requesting_relationship: bool
    individual_war_rating: Optional[int]
    friends: List[User]
    followers: List[User]
    is_pending_request: bool
    partner_avatar_id: Optional[int]
    partner_avatar_type: Optional[int]
    pets: Dict[str, Any]
    pinned_items: List[PinnedItem]
