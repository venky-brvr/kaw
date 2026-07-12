from pydantic import BaseModel


class ImmutableBaseModel(BaseModel):
    class Config:
        """Disallow additional arguments."""

        extra = "forbid"
