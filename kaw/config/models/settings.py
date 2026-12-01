# ruff: noqa
from typing import Optional

from pydantic import BaseModel


class DataPushModel(BaseModel):
    enabled: bool
    base_url: str
    username: str
    password: str


class SettingsConfigModel(BaseModel):
    require_proxy: bool = False
    request_timeout: int = 20
    tech_tree: Optional[str] = None  # Path to TechTree.sqlite; needed by boxes/equipment.
    websocket_enable: bool = False
    websocket_url: str = "wss://api.kingdomsatwar.com/"


class SettingsModel(BaseModel):
    config: SettingsConfigModel
    data_push: Optional[DataPushModel] = None
