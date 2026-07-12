"""Pydantic object utils."""

from pydantic import BaseModel, ConfigDict


class Empty(BaseModel):
    """An empty object.

    Used for typing the return type of an API as an empty dict.

    Ie:

    class Model(BaseModel):
        active_quests: UserQuest | Empty
    """

    model_config = ConfigDict(extra="forbid")
