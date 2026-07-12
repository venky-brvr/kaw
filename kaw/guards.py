"""Authentication and validation guards."""

from __future__ import annotations

from typing import TYPE_CHECKING, Concatenate

from .exceptions import AuthenticationError

if TYPE_CHECKING:
    from collections.abc import Callable

    from .user import User


def requires_logged_in[T, **P](
    wrapped: Callable[Concatenate[User, P], T],
) -> Callable[Concatenate[User, P], T]:
    """A wrapper that asserts the user must be logged in to use the wrapped function."""

    def wrapper(cls: User, *args: P.args, **kwargs: P.kwargs) -> T:
        if not cls.logged_in:
            raise AuthenticationError("account is not logged in.")

        return wrapped(cls, *args, **kwargs)

    return wrapper
