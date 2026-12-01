"""Establish Websocket connections to KaW's server and subscribe to messages."""

import asyncio
import ssl
import threading
from urllib.parse import urlparse

import socks
import structlog
import websockets

from kaw.config import get_auth_context
from kaw.proxy import HttpProxy

from .consumer import LoggingWebsocketMessageConsumer, WebsocketMessageConsumer
from .message import WebsocketSubscriptionMessage
from .message_builder import WebsocketSubscriptionMessageBuilder

logger = structlog.get_logger()

context = get_auth_context()

WS_HEADERS = {
    "Accept-Language": "en_US",
    "channel_id": context.config.kaw.android.channel_id,
    "client_id": context.config.kaw.android.client_id,
    "client_version": context.config.kaw.android.client_version,
    "game_id": "1",
    "Origin": "https://api.kingdomsatwar.com",
}


class WebsocketClient:
    """Minimal websocket client implementing KaW's websocket protocol."""

    def __init__(
        self,
        uri: str,
        proxy: HttpProxy | None,
        access_token: str,
        consumer: WebsocketMessageConsumer | None = None,
    ) -> None:
        self.uri = uri
        parsed = urlparse(uri)
        self.remote_host = parsed.hostname
        self.remote_port = parsed.port
        self.remote_scheme = parsed.scheme
        if self.remote_scheme != "wss":
            raise ValueError("must be a secure websocket")
        if not self.remote_port:
            self.remote_port = 443
        self.proxy = proxy
        self.socket = None
        self.requested_subscriptions: dict[int, str] = {}
        self.access_token = access_token
        self.consumer = consumer or LoggingWebsocketMessageConsumer(
            self.requested_subscriptions,
        )
        self._stop_event = threading.Event()

    def _create_socks5_socket(self) -> socks.socksocket:
        """Create a SOCKS5 enabled socket."""
        assert self.proxy is not None
        sock = socks.socksocket()
        sock.set_proxy(
            proxy_type=socks.SOCKS5,
            addr=self.proxy.host,
            port=self.proxy.port,
            username=self.proxy.username,
            password=self.proxy.password,
        )
        self.socket = sock
        return sock

    def create_connection(
        self,
        additional_headers: websockets.HeadersLike,
    ) -> websockets.connect:
        """Create a connect object for the given pragmas.

        Args:
            additional_headers: Additional headers to use when opening the connection.
        """
        if self.proxy is None:
            # No proxy configured: let websockets open a direct connection.
            return websockets.connect(
                uri=self.uri,
                ssl=ssl.create_default_context(),
                user_agent_header=None,
                compression=None,
                additional_headers=additional_headers,
            )

        socket = self.socket

        if not socket:
            socket = self._create_socks5_socket()

        socket.connect((self.remote_host, self.remote_port))

        return websockets.connect(
            uri=self.uri,
            sock=socket,
            ssl=ssl.create_default_context(),
            user_agent_header=None,
            compression=None,
            additional_headers=additional_headers,
        )

    def get_headers(self) -> dict[str, str]:
        """Get the authorization headers to be sent with the connect message."""
        headers = WS_HEADERS.copy()
        headers["Authorization"] = f"Bearer {self.access_token}"
        return headers

    async def run(self) -> None:
        """Run the client."""
        logger.info("Initializing websocket client loop.")
        async with self.create_connection(self.get_headers()) as websocket:
            if not self._stop_event.is_set():
                await self.setup_subscriptions(websocket)

            while not self._stop_event.is_set():
                try:
                    raw = await websocket.recv(decode=True)
                except websockets.ConnectionClosedOK:
                    logger.info("Websocket connection closed.")
                    self._stop_event.set()
                except asyncio.CancelledError:
                    logger.info("Websocket task was cancelled.")
                    self._stop_event.set()
                    raise
                except Exception:
                    logger.exception("Unexpected websocket error")
                    self._stop_event.set()
                else:
                    if not self._stop_event.is_set():
                        self.consumer.consume(raw)

        if self.socket:
            self.socket.close()

    async def setup_subscriptions(
        self,
        connection: websockets.ClientConnection,
    ) -> None:
        """Setup all of the subscriptions that the app creates.

        Args:
            connection: The current websocket connection.
        """
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_global_chat_subscription(),
        )
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_group_announcement_subscription(),
        )
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_clan_chat_subscription(),
        )
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_private_message_subscription(),
        )
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_gift_subscription(),
        )
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_notices_subscription(),
        )
        await self.subscribe(
            connection,
            WebsocketSubscriptionMessageBuilder.create_quest_notification_subscription(),
        )

    async def subscribe(
        self,
        connection: websockets.ClientConnection,
        message: WebsocketSubscriptionMessage,
    ) -> None:
        """Send a subscription message.

        Args:
            connection: The current websocket connection.
            message: The subscription message to initiate the subscription.
        """
        await connection.send(message.to_string())
        self.requested_subscriptions[message.id] = message.uri

    def close(self) -> None:
        """Terminate the client."""
        logger.info("Closing websocket client.")
        self._stop_event.set()
