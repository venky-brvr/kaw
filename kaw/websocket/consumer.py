from enum import IntEnum
from typing import Protocol

import structlog

from .message import WebsocketReceivedMessage

logger = structlog.get_logger()


class ReceivedMessageStatusCode(IntEnum):
    """Known status codes for received websocket messages."""

    SUCCESS = 200


class ReceivedWebsocketMessageType(IntEnum):
    """Types of received websocket messages."""

    SUBSCRIPTION_ACKNOWLEDGEMENT = 1
    EVENT = 0


class WebsocketMessageConsumer(Protocol):
    """A consumer of received websocket messages."""

    requested_subscriptions: dict[int, str]

    def consume(self, raw: str) -> None:
        """Consume a websocket message."""


class LoggingWebsocketMessageConsumer(WebsocketMessageConsumer):
    """Default message consumer that logs the event."""

    def __init__(self, requested_subscriptions: dict[int, str]) -> None:
        self.requested_subscriptions = requested_subscriptions

    def consume(self, raw: str) -> None:
        """Consume a message.

        Args:
            raw: The raw (decoded) message.
        """
        message = WebsocketReceivedMessage(raw)

        match message.message_type:
            # We don't need to do anything with push events,
            # they can be disposed of.
            case ReceivedWebsocketMessageType.EVENT:
                logger.info(
                    "[Websocket] Received a push message.",
                    payload_keys=message.payload.keys(),
                )
            case ReceivedWebsocketMessageType.SUBSCRIPTION_ACKNOWLEDGEMENT:
                self._handle_subscription_acknowledgement(message)
            case _:
                msg = (
                    "Unsupported websocket message received with type "
                    f"{message.message_type}: {message.payload}"
                )
                raise OSError(msg)

    def _handle_subscription_acknowledgement(
        self,
        message: "WebsocketReceivedMessage",
    ) -> None:
        """Handle a received subscription acknowledgement message.

        Args:
            message: The received subscription acknowledgement message.
        """
        payload = message.payload
        status_code = int(payload["status_code"])
        subscription_id = int(payload["id"])

        # These two cases seem very general, but it's actually exactly
        # how the KaW app does it.
        if status_code == ReceivedMessageStatusCode.SUCCESS:
            uri = self.requested_subscriptions[subscription_id]
            logger.info(
                "[Websocket] Successfully subscribed.",
                uri=uri,
                id=subscription_id,
            )
        else:
            exception = payload.get("exception", None)
            logger.info("[Websocket] Subscription error: %s", exception)
