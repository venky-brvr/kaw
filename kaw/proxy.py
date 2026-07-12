# ruff: noqa: D102
from urllib.parse import urlparse


class HttpProxy:
    """A http proxy."""

    def __init__(self, uri: str) -> None:
        self.uri = uri
        self.parts = urlparse(uri)
        if self.parts.scheme != "http":
            raise ValueError("must be an http proxy")

    @property
    def host(self) -> str:
        if not self.parts.hostname:
            raise ValueError("proxy requires hostname.")
        return self.parts.hostname

    @property
    def port(self) -> int:
        if not self.parts.port:
            raise ValueError("proxy requires port.")
        return self.parts.port

    @property
    def scheme(self) -> str:
        return self.parts.scheme

    @property
    def username(self) -> str | None:
        return self.parts.username

    @property
    def password(self) -> str | None:
        return self.parts.password


class AuthenticatedHttpProxy(HttpProxy):
    """A username/password authenticated http proxy."""

    @property
    def username(self) -> str:
        if not self.parts.username:
            raise ValueError("auth proxy requires username.")
        return self.parts.username

    @property
    def password(self) -> str:
        if not self.parts.password:
            raise ValueError("auth proxy requires password.")
        return self.parts.password
