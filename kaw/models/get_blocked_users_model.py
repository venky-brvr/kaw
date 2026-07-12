from typing import Any

from pydantic import BaseModel


class GetBlockedUsersModel(BaseModel):
    users: list[Any]
    total: int
