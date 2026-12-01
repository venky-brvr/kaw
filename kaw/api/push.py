"""Interactions with the kaw-api service that serves data to the dashboard.

See: https://github.com/breid48/kaw-api#
"""

import contextlib

import requests
import structlog

from kaw.config import settings
from kaw.structs import JSONType

logger = structlog.get_logger()


def _get_access_token(base_url: str) -> str | None:
    """Retrieve an access token from the remote service."""
    data_push = settings.config.data_push
    if data_push is None:
        return None
    with contextlib.suppress(
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
    ):
        response = requests.post(
            f"{base_url}/api/auth/login",  # TODO: Configure entire path in settings.
            json={
                "username": data_push.username,
                "password": data_push.password,
            },
            timeout=15,
        )
        if response.ok:
            return response.json().get("access_token")
        logger.error(f"Error logging in to the API: {response.text}")
    return None


def _get_account_id(base_url: str, access_token: str, user_id: int) -> int | None:
    """Retrieve the account ID for the given user, if it exists."""
    with contextlib.suppress(
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
    ):
        response = requests.get(
            f"{base_url}/api/accounts/list",  # TODO: Configure entire path in settings.
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15,
        )
        if response.ok:
            for account in response.json():
                if int(account["user_id"]) == user_id:
                    return int(account["id"])
        else:
            logger.error(
                f"Error fetching the list of owned accounts from the API: {response.text}",
            )
    return None


def _create_account(base_url: str, access_token: str, data: dict) -> bool:
    """Create a new account record in the remote service."""
    with contextlib.suppress(
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
    ):
        response = requests.post(
            f"{base_url}/api/accounts/create",  # TODO: Configure entire path in settings.
            json={
                "user_id": data["game_user"]["user_id"],
                "username": data["game_user"]["username"],
                "email": data["email_meta"]["email"],
            },
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15,
        )
        if response.ok:
            return True
        logger.error(f"Error creating new 'Account' record in the API: {response.text}")
    return False


def _push_account_data(base_url: str, access_token: str, data: JSONType) -> bool:
    """Push account data to the remote service."""
    with contextlib.suppress(
        requests.exceptions.Timeout,
        requests.exceptions.ConnectionError,
    ):
        response = requests.post(
            f"{base_url}/api/accounts/data/create",  # TODO: Configure entire path in settings.
            json=data,
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=15,
        )
        if response.ok:
            return True
        logger.error(f"Error pushing account data to the API: {response.text}")
    return False


def push_data(data: JSONType) -> None:
    """Push data to a remote service."""
    if not isinstance(data, dict) or "access_token" not in data:
        return

    logger.info(
        "Pushing data to the API.",
        email=data["email_meta"]["email"],
    )

    if settings.config.data_push is None:
        return
    base_url = settings.config.data_push.base_url
    access_token = _get_access_token(base_url)
    if not access_token:
        return

    user_id = int(data["game_user"]["user_id"])
    account_id = _get_account_id(base_url, access_token, user_id)

    if account_id is None:
        logger.info(
            "New Account Detected: Creating 'Account' record in the API",
            email=data["email_meta"]["email"],
        )
        if not _create_account(base_url, access_token, data):
            return

    _push_account_data(base_url, access_token, data)
