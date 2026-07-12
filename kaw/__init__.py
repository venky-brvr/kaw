import logging

from .cache import TokenCache
from .config import (
    AccountConfigJSON,
    AccountConfigYAML,
    AuthContextJSON,
    AuthContextYAML,
    SettingsConfigJSON,
    SettingsConfigYAML,
    get_auth_context,
    get_settings,
    settings,
)
from .exceptions import (
    FIGHT_EXCEPTIONS,
    APIError,
    AuthorizationError,
    DefenderTooWeakError,
    IncorrectActionError,
    InvalidItemError,
    InvalidProxyFormatError,
    InvalidRequestError,
    NotEnoughUnitsError,
    OutOfRangeError,
    SessionExpiredError,
)
from .interface import FightManagerInterface, KingdomManagerInterface
from .manager import FightManager, KingdomManager
from .pool import AccountPool, MultiprocessReservePool, Pool, ReservePool
from .router import OPENAPI_SCHEMA, Router
from .structs import (
    AccountType,
    FightEvent,
    JSONType,
    KingdomEvent,
    UserData,
)
from .user import CrestplateOptions, GrantTypes, User

__all__ = [
    "OPENAPI_SCHEMA",
    "Router",
    "TokenCache",
    "AccountConfigJSON",
    "AccountConfigYAML",
    "AuthContextJSON",
    "AuthContextYAML",
    "SettingsConfigJSON",
    "SettingsConfigYAML",
    "settings",
    "get_auth_context",
    "get_settings",
    "FIGHT_EXCEPTIONS",
    "APIError",
    "AuthorizationError",
    "DefenderTooWeakError",
    "IncorrectActionError",
    "InvalidItemError",
    "InvalidProxyFormatError",
    "InvalidRequestError",
    "NotEnoughUnitsError",
    "OutOfRangeError",
    "SessionExpiredError",
    "FightManagerInterface",
    "KingdomManagerInterface",
    "FightManager",
    "KingdomManager",
    "Pool",
    "AccountPool",
    "MultiprocessReservePool",
    "ReservePool",
    "AccountType",
    "FightEvent",
    "KingdomEvent",
    "UserData",
    "JSONType",
    "CrestplateOptions",
    "GrantTypes",
    "User",
]

logging.basicConfig(
    format="%(message)s",
    level=logging.INFO,
)
