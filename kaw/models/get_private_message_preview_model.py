# ruff: noqa
from typing import List, Optional

from pydantic import BaseModel


class MessagePreview(BaseModel):
    id: int
    game_id: int
    from_user_id: int
    to_user_id: int
    timestamp: int
    message_type: int
    message: str
    info: Optional[str] = None
    bot_name: Optional[str] = None


class UserData(BaseModel):
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int] = None
    class_id: int
    is_online: int


class PreviewItem(BaseModel):
    unread_messages_count: int
    preview: MessagePreview
    has_ongoing_trade: bool
    username: str
    user_data: Optional[UserData] = None


class GetPrivateMessagePreviewModel(BaseModel):
    previews: List[PreviewItem]
    total_unread_message_count: int
