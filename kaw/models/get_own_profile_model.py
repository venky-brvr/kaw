# ruff: noqa
from pydantic import BaseModel
from typing import Any, List, Optional


class Owner(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int] = None
    class_id: int
    combined_stats: int
    guild_id: Optional[int]


class ClanBonus(BaseModel):
    attack: int
    defense: int
    spy_attack: int
    spy_defense: int
    plunder: int


class IndividualWarRound(BaseModel):
    id: int
    name: str
    description: str
    type: int
    season_name: str
    start_date: int
    signup_end_date: int
    end_date: int
    individual_signup: bool
    signed_up: bool


class Follower(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int]
    class_id: int
    combined_stats: int
    guild_id: Optional[int]


class ClanMember(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int]
    class_id: int
    combined_stats: int
    guild_id: Optional[int]


class GuildUserInfo(BaseModel):
    guild_name: Optional[str] = None
    guild_id: Optional[int] = None
    role: Optional[int] = None
    title: Optional[str] = None
    guild_avatar_id: Optional[int] = None


class GuildItem(BaseModel):
    game_id: int
    guild_id: int
    item_id: int
    count: int
    world: int
    location: int
    expire_date: Optional[float] = None
    last_modified: Optional[int] = None
    type: int


class GetOwnProfileModel(BaseModel):
    fights_won: int
    fights_won_offensive: int
    fights_won_defensive: int
    fights_lost: int
    fights_lost_offensive: int
    fights_lost_defensive: int
    assassinates_won_offensive: int
    assassinates_won_defensive: int
    assassinates_lost_offensive: int
    assassinates_lost_defensive: int
    scouts_won_offensive: int
    scouts_won_defensive: int
    scouts_lost_offensive: int
    scouts_lost_defensive: int
    steals_won_offensive: int
    steals_won_defensive: int
    steals_lost_offensive: int
    steals_lost_defensive: int
    missions_completed: int
    owner: Optional[Owner] = None
    value: int
    clan_bonus: ClanBonus
    guild_user_info: Optional[GuildUserInfo]
    status_message: str
    recent_gifts: List[str]
    location: str
    bio: str
    guild_items: List[GuildItem]
    individual_war_rounds: List[IndividualWarRound]
    partner_id: Optional[int]
    partner_username: Optional[str]
    individual_war_rating: Optional[int]
    friends: List[dict[Any, Any]]
    followers: List[Follower]
    clan_members: List[ClanMember]
    partner_avatar_id: Optional[int]
    partner_avatar_type: Optional[int]
    friend_count: Optional[int]
    follower_count: Optional[int]
