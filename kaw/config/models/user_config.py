# ruff: noqa
from typing import Dict, NotRequired, Optional, TypedDict

from pydantic import RootModel

from ._base import ImmutableBaseModel


class ClientInformation(ImmutableBaseModel):
    # af_id: str - Not required for requests authenticating with refresh_token.
    android_advertising: str
    android_id: str
    app_set_id: str
    bundle_id: str
    country: str
    dpi: str
    ether_map: Dict[str, str]
    hardware_version: str
    language: str
    limit_ad_tracking: bool
    locale: str
    os_build: str
    os_name: str
    os_version: str
    referrer: str
    screen_size: str
    user_agent: str
    version_name: str


class UserConfigModel(ImmutableBaseModel):
    email: str
    clan_name: str
    client_information: ClientInformation
    last_applied: Dict[str, float]
    sleep_time_start: int
    sleep_time_end: int
    newsfeed_last_viewed: int
    password: str
    type: str
    device_id: str
    proxy: Optional[str] = None  # Optional: omit or leave empty to connect directly.
    refresh_token: str


class MainModel(RootModel[Dict[str, UserConfigModel]]):
    root: Dict[str, UserConfigModel]


class UserConfig(TypedDict):
    email: str
    clan_name: str
    client_information: ClientInformation
    last_applied: Dict[str, float]
    newsfeed_last_viewed: int
    password: str
    type: str
    device_id: str
    proxy: NotRequired[Optional[str]]
    refresh_token: str
