# ruff: noqa
from typing import List, Optional, Union

from pydantic import BaseModel, Field


class UserData(BaseModel):
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int] = None
    class_id: int


class ClanChatMessage(BaseModel):
    """A message in ally chat (ac)."""

    id: int
    user_id: int
    username: str
    message: str
    timestamp: int
    user_data: UserData


class GlobalMessage(BaseModel):
    """A message in world chat (wc)."""

    id: int
    message_type: int
    username: str
    username_rgb: Optional[int] = None
    message: str
    timestamp: int
    region: int
    user_id: Optional[int] = None
    user_data: Optional[UserData] = None


class GroupAnnouncementMessage(BaseModel):
    """Clan world chat messages.

    These are the messages with the *papyrus* background,
    with the clans epic battle annotated.
    """

    id: int
    username: str
    message: str
    timestamp: int
    region: int
    user_id: int
    group_id: int
    group_name: str
    group_mission: Optional[str] = None
    end_date: Optional[int] = None
    username_rgb: Optional[int] = None


class GlobalTopic(BaseModel):
    """The world chat announcement."""

    id: int
    topic: str


class GuildChatMessage(BaseModel):
    """A message in clan chat (cc)"""

    id: int
    user_id: Optional[int] = None
    username: str
    message: str
    timestamp: int
    username_rgb: Optional[int] = None
    message_type: int
    item_id: Optional[int] = None
    group_id: int
    info: Optional[str] = None
    user_data: Optional[UserData] = None


class GuildTopic(BaseModel):
    """The clan announcement (ca)."""

    id: int
    topic: str
    needs_notification: Optional[bool] = None
    category: int


class PollChatModel(BaseModel):
    clan_chat: List[ClanChatMessage]
    global_messages: List[GlobalMessage]
    group_announcement_messages: List[GroupAnnouncementMessage]
    global_topics: List[GlobalTopic]
    global_player_announcements: List
    guild_chat: Optional[List[GuildChatMessage]] = Field(default_factory=list)
    guild_topic: Optional[GuildTopic]
    party_chat: Optional[Union[List, None]]
    party_topic: Optional[Union[List, None]]
