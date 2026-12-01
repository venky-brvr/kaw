"""HTTP Headers Models."""

import re
from typing import Any, Dict, Generic, TypeVar

from pydantic import BaseModel, Field, field_validator

VALID_PROXY_RE = r"^(https?)://([\w-]+):([\w-]+)@([\w.-]+):(\d+)/?$"


class HeadersModel(BaseModel):
    """HTTP Headers model for requests that do not require authorization."""

    content_type: str = Field(alias="Content-Type")
    Accept: str
    accept_encoding: str = Field(alias="Accept-Encoding")
    accept_language: str = Field(alias="Accept-Language")
    user_agent: str = Field(alias="user-agent")
    Host: str
    Connection: str


class AuthorizationHeadersModel(HeadersModel):
    """HTTP Headers model for requests that require authorization."""

    Authorization: str


HeadersT = TypeVar("HeadersT", bound=HeadersModel)


class BaseRequestModel(BaseModel, Generic[HeadersT]):
    """Base request model providing standard data validation."""

    proxy: str | None = None
    url: str
    headers: HeadersT

    @field_validator("proxy")
    @classmethod
    def valid_proxy(cls, v: str | None) -> str | None:
        """Validate the proxy. No proxy (None or empty) means a direct connection."""
        if not v:
            return None
        if not bool(re.match(VALID_PROXY_RE, v)):
            raise ValueError("invalid proxy format %s.", v)
        return v

    @field_validator("url")
    @classmethod
    def valid_url(cls, v: str) -> str:
        """Validate the URL."""
        if not v.startswith("/game/"):
            raise ValueError("url must start with /game/")
        if not v.endswith("/"):
            raise ValueError("url must end with /")
        return v

    def headers_dump(self) -> Dict[str, Any]:
        """Dump the headers to a dictionary."""
        return self.headers.model_dump(by_alias=True)


class RequestModel(BaseRequestModel[HeadersModel]):
    """Model for requests that do not require authentication."""

    headers: HeadersModel


class AuthenticatedRequestModel(BaseRequestModel[AuthorizationHeadersModel]):
    """Model for requests that do require authentication."""

    headers: AuthorizationHeadersModel
