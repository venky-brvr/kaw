# ruff: noqa
from typing import List, Optional

from pydantic import BaseModel, RootModel


class Friend(BaseModel):
    user_id: int
    username: str
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int] = None
    class_id: int
    combined_stats: int
    guild_id: Optional[int] = None
    bidirectional: bool
    strength: int
    status_message: Optional[str] = None
    is_online: int
    recent_gifts: List


class GetFriendsModel(RootModel):
    root: list[Friend]
