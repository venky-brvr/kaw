"""OAuth Session Interface."""

from abc import ABC, abstractmethod
from typing import Any, Mapping, Union


class OAuthSession(ABC):
    """OAuth session inteface."""

    @abstractmethod
    def __init__(self, *args: Any, **kwargs: Any) -> None: ...  # noqa: ANN401

    @abstractmethod
    def get_headers(self) -> Mapping[str, Any]:
        """Get the base HTTP headers for this session."""

    @abstractmethod
    def get_headers_auth(self) -> Mapping[str, Any]:
        """Get the HTTP headers with bearer authentication for this session."""

    @abstractmethod
    def get_email(self) -> str:
        """Get the email attached to this session."""

    @abstractmethod
    def get_password(self) -> str:
        """Get the password attached to this session."""

    @abstractmethod
    def get_proxy(self) -> str | None:
        """Get the HTTP proxy for this session, or None for a direct connection."""

    @abstractmethod
    def get_refresh_token(self) -> Union[str, None]:
        """Get the OAuth refresh token attached to this session."""

    @abstractmethod
    def get_access_token(self) -> Union[str, None]:
        """Get the OAuth access token attached to this session."""
