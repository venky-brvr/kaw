# ruff: noqa
from pydantic import BaseModel


class SetStatusMessageModel(BaseModel):
    game_id: int
    user_id: int
    last_date_changed: float
    message: str
