from .message import WebsocketSubscriptionMessage


class WebsocketSubscriptionMessageBuilder:
    """Builder for WebsocketSubscriptionMessage instances."""

    @classmethod
    def create_subscription_message(
        cls,
        uri: str,
        query: dict[str, str] | None = None,
    ) -> WebsocketSubscriptionMessage:
        """Create a subscription message.

        Args:
            uri: The URI of the subscription.
            query: The query parameters for the subscription.
        """
        return WebsocketSubscriptionMessage(uri, query)

    @classmethod
    def create_global_chat_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for global chat events.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to the global chat feed.
        """
        return cls.create_subscription_message(
            "/game/subscribe/global_chat/",
            query={},
        )

    @classmethod
    def create_group_announcement_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for group announcement events.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to group announcement chat.
        """
        return cls.create_subscription_message(
            "/game/subscribe/group_announcement_chat/",
        )

    @classmethod
    def create_clan_chat_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for clan chat events.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to clan chat.
        """
        return cls.create_subscription_message(
            "/game/subscribe/clan_chat/",
        )

    @classmethod
    def create_private_message_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for private message events.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to private messages.
        """
        return cls.create_subscription_message(
            "/game/subscribe/private_messages/",
        )

    @classmethod
    def create_gift_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for gift notifications.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to gift events.
        """
        return cls.create_subscription_message(
            "/game/subscribe/gift/",
        )

    @classmethod
    def create_notices_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for notice updates.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to notices.
        """
        return cls.create_subscription_message(
            "/game/subscribe/notices/",
        )

    @classmethod
    def create_quest_notification_subscription(cls) -> WebsocketSubscriptionMessage:
        """Create a subscription message for quest notifications.

        Returns:
            A `WebsocketSubscriptionMessage` subscribing to quest notifications.
        """
        return cls.create_subscription_message(
            "/game/subscribe/quest_notifications/",
        )
