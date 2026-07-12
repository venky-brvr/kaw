# ruff: noqa
from pydantic import BaseModel

from ._base import ImmutableBaseModel


class AndroidModel(ImmutableBaseModel):
    version: int
    client_version: int
    channel_id: int
    client_id: str
    scope: str
    client_secret: str
    # bundle_id for logging in with email password?


class ClientInformationModel(BaseModel):
    version_name: str


class DataModel(BaseModel):
    android: AndroidModel
    client_information: ClientInformationModel


class AuthContextModel(BaseModel):
    kaw: DataModel
