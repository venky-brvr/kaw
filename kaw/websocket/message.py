import json
import math
import random
from dataclasses import dataclass


class WebsocketReceivedMessage:
    """A received websocket message."""

    def __init__(self, raw: str) -> None:
        self.raw = raw
        self.parsed = json.loads(self.raw)
        if not ("type" in self.parsed and "payload" in self.parsed):
            raise OSError(f"invalid websocket message format: {self.parsed}")

    @property
    def message_type(self) -> int:
        return int(self.parsed["type"])  # TODO: Hopefully this can't return True/False

    @property
    def payload(self) -> dict[str, str]:
        return self.parsed["payload"]


@dataclass
class WebsocketSubscriptionMessage:
    """An outgoing websocket subscription request message."""

    uri: str
    query: dict[str, str] | None
    id: int | None = None

    def get_id(self) -> int:
        """Get the ID of the subscription message.

        Pulled from: /sources/ata/squid/core/managers/SubscriptionManager.java
        """
        return math.floor(random.random() * 2.147483647e9)  # noqa: S311

    def to_json(self) -> dict[str, str | int | dict[str, str]]:
        """Serialize the message to a JSON object."""
        if not self.id:
            self.id = self.get_id()

        data = {
            "id": self.id,
            "uri": self.uri,
            "method": "SUBSCRIBE",
        }
        # We only want a "query" key if it's explicitly set.
        if self.query:
            data["query"] = self.query

        return data

    def to_string(self) -> str:
        """Serialize the message to a JSON string."""
        return json.dumps(self.to_json())
