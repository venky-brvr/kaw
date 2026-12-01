from pydantic import BaseModel, ConfigDict


class ImmutableBaseModel(BaseModel):
    """Base model that disallows additional arguments."""

    model_config = ConfigDict(extra="forbid")
