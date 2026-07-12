"""General exception classes."""

from typing import Dict, Type

AUTH_ERROR_MSG = "no access token"
MISSING_HEADERS_ERROR_MSG = "headers are required."
INVALID_PROXY_FORMAT_ERROR_MSG = "invalid proxy format: %s. Proxies should adhere to the following scheme: http://username:password@ipaddress:port/"


class AuthenticationError(Exception):
    """Client authentication errors."""


class AuthorizationError(Exception):
    """API Auth Errors."""


class APIError(Exception):
    """General API Exceptions."""


class FunctionCallValidationError(Exception):
    """Invalid arguments supplied to a request."""


class InvalidProxyFormatError(Exception):
    """Invalid Proxy Format."""


class DefenderTooWeakError(Exception):
    """Failed PvP action due to the defender being too weak."""


class OutOfRangeError(Exception):
    """Failed PvP action due to the defender being out of range."""


class NotEnoughUnitsError(Exception):
    """Failed PvP action due to the user having 0 units."""


class InvalidItemError(Exception):
    """Failed PvE item action due to using the incorrect item."""


class IncorrectActionError(Exception):
    """Incorrect action type used on a PvE action."""


class InvalidRequestError(Exception):
    """Invalid request to the API.

    This is most frequently observed when making an action request
    to an epic battle that has ended.
    """


class SessionExpiredError(Exception):
    """OAuth session expired."""


class FailureError(Exception):
    """Friendly request failure.

    These are any responses containing 'exception' from the server.

    These types of errors are friendly, in that they do not always suggest incorrect
    behavior. For instance, trying to attack an epic battle with 0 troops - a perfectly
    legal and commonplace action - will return a response containing "exception".
    """


# PvP and PvE exceptions.
# TODO: Trying to hit an EB that has not started.
FIGHT_EXCEPTIONS: Dict[str, Type[Exception]] = {
    "Not enough units.": NotEnoughUnitsError,
    "Defender is too weak": DefenderTooWeakError,
    "You are too strong for this opponent": OutOfRangeError,
    "You are too weak for this opponent": OutOfRangeError,
    "No items specified": InvalidItemError,  # Trying to hit item without item selected
    "Action would have no effect": IncorrectActionError,  # wrong action
    "Invalid request": InvalidRequestError,  # EB Ended
    "invalid literal": InvalidRequestError,  # EB Ended? (ie: invalid literal in r.text)
    "session expired": SessionExpiredError,  # This has to be an "in" comparison
}
