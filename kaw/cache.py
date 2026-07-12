"""Token cache serving a group of accounts.

Wraps the `cacheing.VTTLCache` object.
"""

from typing import TYPE_CHECKING, Any, Optional, Protocol

from cacheing import VTTLCache  # type: ignore  # noqa: PGH003

if TYPE_CHECKING:
    from collections.abc import MutableMapping


class Callback(Protocol):
    """Required structure of a cache callback function."""

    def __call__(self, key: Any, value: Any) -> Any: ...  # noqa: D102, ANN401


class TokenCache:
    """Store OAuth tokens for a random duration."""

    def __init__(self, size: int, callback: Optional[Callback] = None) -> None:
        self.cache: MutableMapping[str, Any] = VTTLCache(size, callback)

    def expired(self, _key: str) -> bool:
        """Check if a token is expired.

        Args:
            _key (hashable): Key (email) to lookup.
        """
        return _key in self.cache

    def fetch(self, _key: str) -> Any:  # noqa: ANN401
        """Fetch a token from the cache.

        Args:
            _key (hashable): Key (email) to lookup.
        """
        return self.cache[_key]
