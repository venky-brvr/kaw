# ruff: noqa
from pydantic import BaseModel


class DataPushModel(BaseModel):
    enabled: bool
    base_url: str
    username: str
    password: str


class SettingsConfigModel(BaseModel):
    require_proxy: bool
    request_timeout: int
    tech_tree: str
    websocket_enable: bool
    websocket_url: str


class SettingsModel(BaseModel):
    config: SettingsConfigModel
    data_push: DataPushModel
