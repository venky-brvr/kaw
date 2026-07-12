# ruff: noqa
from typing import Optional

from pydantic import BaseModel, RootModel


class UserData(BaseModel):
    avatar_type: int
    avatar_id: int
    superpower_expire_date: Optional[int] = None
    class_id: int


class CommentModel(BaseModel):
    id: int
    user_id: int
    username: str
    comment: str
    timestamp: int
    active: bool
    user_data: UserData


class GetWallPostsModel(RootModel):
    root: list[CommentModel]
