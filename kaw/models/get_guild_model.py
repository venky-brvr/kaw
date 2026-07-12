# ruff: noqa
from typing import Any, Optional, List, Dict

from pydantic import BaseModel


class GuildRoleLimit(BaseModel):
    id: int
    limit: int


class GuildAchievement(BaseModel):
    game_id: int
    guild_id: int
    achievement_id: int
    level: int
    last_updated: float


class GuildItem(BaseModel):
    game_id: int
    guild_id: int
    item_id: int
    count: int
    world: int
    location: int
    expire_date: Optional[int] = None
    last_modified: Optional[int] = None
    type: int


class GuildInstance(BaseModel):
    id: int
    group_mission_id: int
    group_id: int
    group_name: str
    title: str
    description: str
    start_date: int
    end_date: int
    forfeit: bool
    completed: bool
    reward_distributed: bool
    plunder: int
    brief_description: Optional[str] = None


class Guild(BaseModel):
    id: int
    game_id: int
    owner_id: int
    group_avatar_id: Optional[int] = None
    name: str
    tag: Optional[str] = None
    description: str
    permanent: bool
    exclusive: bool
    member_limit: Optional[int] = None
    expire_date: Optional[int] = None
    create_date: int
    delete_date: Optional[int] = None
    region: Optional[str] = None
    language: Optional[str] = None
    active: bool
    join_policy: int
    required_stats: int
    allow_join: bool
    auto_accept_join: bool
    permanent_limit: int
    max_permanent_limit: int
    role_limit: Dict[int, int]
    max_role_limit: Dict[int, int]
    war_request: Optional[str] = None
    war: Optional[str] = None
    instance: GuildInstance
    war_rating: Optional[int] = None
    war_ranking: Optional[str] = None
    invites_blocked: bool
    guild_achievements: List[GuildAchievement]
    guild_items: List[GuildItem]
    guild_event_items: List[GuildItem] = []
    guild_avatars: List[str] = []
    auto_kick_time: int


class GuildInfo(BaseModel):
    guild_name: Optional[Any]
    guild_id: Optional[Any]
    event_id: Optional[Any]
    event_type: Optional[Any]
    event_state: Optional[Any]
    event_state_start: Optional[Any]
    event_state_end: Optional[Any]
    war_id: Optional[Any]
    war_state: Optional[Any]
    war_state_start: Optional[Any]
    war_state_end: Optional[Any]
    instance_id: Optional[Any]
    instance_state: Optional[Any]
    instance_state_start: Optional[Any]
    instance_state_end: Optional[Any]
    instance_group_mission_id: Optional[Any]
    instance_group_mission_type: Optional[Any]
    active_guild_war_round_status: Optional[Any]
    happy_hours: List[Any]
    guild_avatar_id: Optional[Any]
    role: Optional[Any]
    permanent_member_guilds: List[Any]


class GuildWarRound(BaseModel):
    id: int
    name: str
    description: str
    type: int
    season_name: str
    start_date: float
    signup_end_date: float
    end_date: float
    individual_signup: bool
    signed_up: bool


class GetGuildModel(BaseModel):
    guild: Guild
    guild_info: Optional[GuildInfo] = None
    role: Optional[int] = None
    guild_war_rounds: Optional[List[GuildWarRound]] = None
