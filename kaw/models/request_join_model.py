# ruff: noqa
from pydantic import BaseModel
from typing import Optional, List, Dict, Any


class Instance(BaseModel):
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
    brief_description: str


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
    expire_date: Optional[Any]
    last_modified: Optional[int] = None
    type: int


class Guild(BaseModel):
    id: int
    game_id: int
    owner_id: int
    group_avatar_id: Optional[Any]
    name: str
    tag: Optional[Any]
    description: str
    permanent: bool
    exclusive: bool
    member_limit: Optional[Any]
    expire_date: Optional[Any]
    create_date: int
    delete_date: Optional[Any]
    region: Optional[Any]
    language: Optional[Any]
    active: bool
    join_policy: int
    required_stats: int
    allow_join: bool
    auto_accept_join: bool
    permanent_limit: int
    max_permanent_limit: int
    role_limit: Dict[int, int]
    max_role_limit: Dict[int, int]
    war_request: Optional[Any]
    war: Optional[Any]
    instance: Instance
    war_rating: Optional[Any]
    war_ranking: Optional[Any]
    invites_blocked: bool
    guild_achievements: List[GuildAchievement]
    guild_items: List[GuildItem]
    guild_event_items: List[Any]
    guild_avatars: List[Any]
    auto_kick_time: int


class RequestJoinModel(BaseModel):
    guild: Guild
    guild_info: Optional[Any]
    role: int
    guild_war_rounds: List[Any]
