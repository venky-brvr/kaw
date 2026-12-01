"""User actions router.

This module forwards calls to the Router, and is intended to serve as
the public API that expresses API calls in an intuitive way through
canonically named methods with arguments being the contents of the
request body.

Function names should match the "x-alias" name defined in the OpenAPI
schema, which thus calls the corresponding action of the same name.
"""

import json
import time
import warnings
from collections.abc import Callable
from enum import Enum
from typing import (
    Any,
    Concatenate,
    Literal,
    Optional,
    ParamSpec,
    TypeVar,
    Union,
    cast,
)

from .api import push_data
from .asynchronous import AsyncDaemonManager
from .config import AuthContext, settings
from .exceptions import AUTH_ERROR_MSG, AuthorizationError, FailureError
from .guards import requires_logged_in
from .interface import (
    FightManagerInterface,
    KingdomManagerEventInfo,
    KingdomManagerInterface,
)
from .manager import FightManager, KingdomManager, NewItemManager
from .models import (
    Achievement,
    CollectCompetitionRewardsModel,
    CollectUserQuestModel,
    CollectUserRewardModel,
    CurrentUserRewardsModel,
    DropAllyModel,
    EnchantModel,
    EpicBattleFightModel,
    FightModel,
    # GetAchievementsModel,
    GetActiveUserQuestsModel,
    GetAlliesModel,
    GetAllyDropValueModel,
    GetBattleListModel,
    GetBlockedUsersModel,
    GetCompetitionGameStateModel,
    GetFriendsModel,
    GetGuildModel,
    GetMissionModel,
    GetOwnProfileModel,
    GetPrivateMessagePreviewModel,
    GetProductsModel,
    GetProfileModel,
    GetProgressModel,
    GetTargetModel,
    GetUserQuestHistoryModel,
    GetUserQuestTaskStatesModel,
    GetWallPostsModel,
    HistoryUserRewardsModel,
    LeaveGuildModel,
    LoginModel,
    OpenBoxModel,
    PollChatModel,
    PollNoticesModel,
    PollRegenModel,
    PurchaseAllyModel,
    PurchaseBuildingModel,
    PurchaseLandModel,
    RequestJoinModel,
    SearchAlliesModel,
    SetStatusMessageModel,
    StartQuestlineModel,
    TransmuteModel,
    UpgradeBuildingModel,
    many,
    to_model,
)
from .parser import parser
from .proxy import AuthenticatedHttpProxy
from .request import AuthHeaders, Headers
from .router import Router
from .session import OAuthSession
from .structs import (
    AccountType,
    FightEvent,
    JSONType,
    KingdomEvent,
    ShowcaseFilterType,
    ShowcaseSortOrder,
    UserData,
)
from .websocket import WebsocketClient, WebsocketMessageConsumer

DISABLE_2FA = True


P = ParamSpec("P")
T = TypeVar("T")


def invoke_after_method(
    f: str,
) -> Callable[
    [Callable[Concatenate["User", P], T]],
    Callable[Concatenate["User", P], T],
]:
    """Wrap 'method' and call 'f' after 'method' executes.

    Args:
        f (callable): Function to execute after the wrapped function is called.
    """

    def decorator(
        method: Callable[Concatenate["User", P], T],
    ) -> Callable[Concatenate["User", P], T]:
        def wrapper(
            self: Any,
            /,
            *args: P.args,
            **kwargs: P.kwargs,
        ) -> T:
            result = method(self, *args, **kwargs)
            getattr(self, f)()
            return result

        return wrapper

    return decorator


class GrantTypes(str, Enum):
    """OAuth grant types."""

    PASSWORD = "password"
    REFRESH_TOKEN = "refresh_token"


class CrestplateOptions(Enum):
    """Crestplate usage options."""

    USE_PLATES = True
    USE_GOLD = False


UserAttribute = Literal[
    "id_",
    "email",
    "password",
    "proxy",
    "device_id",
    "client_information",
]


class User(OAuthSession):
    """User base class.

    Represents an abstract user and the generalized actions they can perform.
    Intended to be sub-classed or injected into more concrete implementations.
    Implements various general-purpose methods that can be overwritten.

    'poll()' is called after every method is called, see '__getattribute__'.

    Attributes:
        data (UserData): The dataclass storing relevant user metadata.
        router (Router): Object routing requests.
        email (str): The accounts email.
        password (str): The accounts password.
        proxy (str | None): The accounts proxy, or None to connect directly.
        device_id (str): The accounts device id.
        client_information (dict): The accounts client information.
        context (AuthContext): The configuration object.
    """

    id_ = AccountType.USER

    def __init__(
        self,
        email: str,
        password: str,
        proxy: str | None,
        device_id: str,
        client_information: dict[str, Any],  # TypedDict?
        refresh_token: str,
        clan_name: str,
        last_applied: dict[str, float],
        newsfeed_last_viewed: float,
        sleep_time_start: int,
        sleep_time_end: int,
        context: AuthContext,
    ) -> None:
        self.context = context
        self.email = email
        self.password = password
        self.proxy = proxy
        self.device_id = device_id
        self.client_information = client_information
        self.data = UserData()
        self.data.refresh_token = refresh_token
        self.data.home_guild_name = clan_name
        self.data.last_applied = last_applied
        self.data.newsfeed_last_viewed = newsfeed_last_viewed
        self.data.sleep_time_start = sleep_time_start
        self.data.sleep_time_end = sleep_time_end
        self.events: list[Callable[[JSONType], Any]] = [NewItemManager.update]
        self.router = Router(self)
        self.logged_in = False
        self._websocket_daemon = None

    def __enter__(self) -> None:
        """Initialize resources.

        Login and initiate websocket subscriptions on a separate thread.
        """
        if not self.logged_in:
            self.refresh()
        if not settings.config.config.websocket_enable:
            warnings.warn(
                "Websocket connections are not enabled. Please set "
                "'websocket_enable' to 'True' in your settings file.",
                stacklevel=1,
            )
            return
        access_token = self.get_access_token()
        if not self.logged_in or not access_token:
            warnings.warn(
                "Can't establish websocket connections because the user "
                "isn't logged in.",
                stacklevel=1,
            )
            return
        client = self.initiate_websocket_client()
        self._websocket_daemon = AsyncDaemonManager(client)
        self._websocket_daemon.start()

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Cleanup the users resources, including the websocket daemon, and logout."""
        if not self._websocket_daemon:
            return
        self._websocket_daemon.close_resources()
        self._websocket_daemon = None
        self.logout()

    def update(self, response_json: JSONType) -> None:
        """Update the internal data struct.

        Args:
            response_json (dict): OAuth JSON response.
        """
        res = parser.parse(response_json)
        for field in res:
            if field not in self.data.__dict__:
                continue
            self.data.__dict__[field] = res[field]

    def initiate_websocket_client(
        self, consumer: WebsocketMessageConsumer | None = None
    ) -> WebsocketClient:
        """Initiate websocket subscriptions and listen for messages."""
        access_token = self.get_access_token()
        assert access_token
        proxy_obj = AuthenticatedHttpProxy(self.proxy) if self.proxy else None
        client = WebsocketClient(
            uri=settings.config.config.websocket_url,
            proxy=proxy_obj,
            access_token=access_token,
            consumer=consumer,
        )
        return client

    def on_login(self, response_json: JSONType) -> None:
        """Post-login callback hook.

        Calls the internal parser in order to refresh user data with the updated account
        data from the oauth response. Invokes the post-login events.

        Args:
            response_json (dict): OAuth JSON response.
        """
        self.logged_in = True
        self.update(response_json)
        for event in self.events:
            event(response_json)
        if settings.config.data_push and settings.config.data_push.enabled:
            # TODO: Add `last_push` time and `push_interval` to settings.
            # Only push every `push_interval` amount of time.
            push_data(response_json)

    def on_logout(self) -> None:
        """Logout callback hook."""
        self.logged_in = False

    @to_model(PollNoticesModel)
    @requires_logged_in
    def poll_notices(self) -> Any:
        """Poll Newsfeed.

        Returns
            PollNoticesModel: Poll notices response.
        """
        response_json = self.router.poll_notices()
        # self.update(response_json["player_packet"])
        return response_json

    @to_model(PollChatModel)
    @requires_logged_in
    def poll_chat(self) -> Any:
        """Poll chat.

        Returns:
            PollChatModel: Model containing the messages in clan chat, world chat and
                ally chat.
        """
        return self.router.poll_chat(receive_group_announcement_enabled=True)

    @to_model(PollRegenModel)
    @requires_logged_in
    def poll_regen(self) -> Any:
        """Poll regen.

        Returns:
            PollRegenModel: Model containing users building troop and spy counts.
        """
        return self.router.poll_regen(receive_group_announcement_enabled=True)

    @to_model(GetBlockedUsersModel)
    @requires_logged_in
    def get_blocked_users(self) -> Any:
        """Get the users that the account has blocked.

        Returns:
            GetBlockedUsersModel: Model containing a list of blocked player objects.
        """
        return self.router.get_blocked_users()

    @to_model(LoginModel)
    def login(self) -> Any:
        """Generate a new Refresh Token.

        Returns:
            LoginModel: Login response.
        """
        if DISABLE_2FA:
            raise NotImplementedError(
                "requests that trigger 2FA are not currently supported.",
            )

        response_json = self.router.login(
            **self.context.config.kaw.android.model_dump(),
            username=self.email,
            password=self.password,
            grant_type=GrantTypes.PASSWORD.value,
            device_id=self.device_id,
            client_information=json.dumps(self.client_information),
            last_asset_invalidation_id_received="-1",
        )
        self.on_login(response_json)
        return response_json

    @requires_logged_in
    def logout(self) -> bool:
        """Logout.

        Returns:
            bool: True if the logout was successful.
        """
        response_json = self.router.logout()
        self.on_logout()
        return response_json

    @to_model(LoginModel)
    def refresh(self) -> Any:
        """Login using refresh token authentication.

        If the account does not have a refresh token acquired, or
        the account is already logged in, an error will be thrown.

        Returns
            dict: Login response.
        """
        if not self.data.refresh_token:
            raise ValueError("No refresh token provided.")

        response_json = self.router.login(
            **self.context.config.kaw.android.model_dump(),
            refresh_token=self.data.refresh_token,
            grant_type=GrantTypes.REFRESH_TOKEN.value,
            client_information=json.dumps(self.client_information),
            last_asset_invalidation_id_received="-1",
        )
        self.on_login(response_json)
        return response_json

    @to_model(GetProfileModel)
    @requires_logged_in
    def get_profile(self, profile_user_id: int) -> Any:
        """Fetch a users profile by user ID."""
        return self.router.get_profile(
            profile_user_id=profile_user_id,
        )

    @to_model(GetOwnProfileModel)
    @requires_logged_in
    def get_own_profile(self) -> Any:
        """Fetch your own profile."""
        return self.router.get_own_profile()

    @to_model(GetProfileModel)
    @requires_logged_in
    def get_profile_by_username(self, profile_username: str) -> Any:
        """Fetch a users profile by username."""
        return self.router.get_profile_by_username(
            profile_username=profile_username,
        )

    # TODO: many_dict decorator
    @to_model(GetActiveUserQuestsModel)
    @requires_logged_in
    def get_active_user_quests(self) -> Any:
        """Get the users active quests.

        The data must be accessed through the "root" property on
        the "GetActiveUserQuestsModel".
        """
        return self.router.get_active_user_quests()

    @to_model(SetStatusMessageModel)
    @requires_logged_in
    def set_status_message(self, message: str) -> Any:
        """Modify your banner message."""
        return self.router.set_status_message(
            message=message,
        )

    @many
    @to_model(GetAlliesModel)
    @requires_logged_in
    def get_allies(self, profile_user_id: Optional[int] = None) -> Any:
        """Get your own allies or someone elses allies.

        Args:
            profile_user_id: The ID of the account to lookup allies for.
                             Leave empty to fetch the allies of the calling account.
        """
        body = {"profile_user_id": profile_user_id} if profile_user_id else {}

        return self.router.get_allies(
            **body,
        )

    def get_achievements(self) -> list[Achievement]:
        """Fetch a users achievments."""
        raise NotImplementedError

    @to_model(SearchAlliesModel)
    @requires_logged_in
    def search_allies(self, max_cost: int, offset: int) -> Any:
        """Search for allies in a price range."""
        body = {"min_cost": 0, "max_cost": max_cost, "offset": offset, "limit": 50}
        return self.router.search_allies(
            **body,
        )

    @to_model(PurchaseAllyModel)
    @requires_logged_in
    def purchase_ally(self, ally_id: int) -> Any:
        """Hire a new ally.

        Args:
            ally_id (int): The user ID of the ally.
        """
        return self.router.purchase_ally(
            clan_member_id=ally_id,
        )

    @to_model(DropAllyModel)
    @requires_logged_in
    def drop_ally(self, ally_id: int) -> Any:
        """Drop an ally.

        Args:
            ally_id (int): The user ID of the ally.
        """
        return self.router.drop_ally(
            clan_member_id=ally_id,
        )

    @to_model(GetAllyDropValueModel)
    @requires_logged_in
    def get_ally_drop_value(self, ally_id: int) -> Any:
        """Get the current drop value of an ally.

        Args:
            ally_id (int): The user ID of the ally.
        """
        return self.router.get_ally_drop_value(
            clan_member_id=ally_id,
        )

    @to_model(FightModel)
    @requires_logged_in
    def attack(
        self,
        target_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Attack a player.

        Args:
            target_id (int): The user ID of the target.
            manager (FightManagerInterface): The event manager.
        """
        manager = manager if manager else FightManager()

        response_json = self.router.attack(
            defender_id=target_id,
        )
        manager.event(response_json, FightEvent.ATTACK, self.data)
        return response_json

    @to_model(FightModel)
    @requires_logged_in
    def steal(
        self,
        target_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Steal a player.

        Args:
            target_id (int): The user ID of the target.
            manager (FightManagerInterface): The event manager.
        """
        manager = manager if manager else FightManager()

        response_json = self.router.steal(
            defender_id=target_id,
        )
        manager.event(response_json, FightEvent.STEAL, self.data)
        return response_json

    @to_model(FightModel)
    @requires_logged_in
    def assassinate(
        self,
        target_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Assassinate a player.

        Args:
            target_id (int): The user ID of the target.
            manager (FightManagerInterface): The event manager.
        """
        manager = manager if manager else FightManager()

        response_json = self.router.assassinate(
            defender_id=target_id,
        )
        manager.event(response_json, FightEvent.ASSASSINATE, self.data)
        return response_json

    @to_model(FightModel)
    @requires_logged_in
    def scout(
        self,
        target_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Scout a player.

        Args:
            target_id: The user ID of the target.
            manager: The event manager.
        """
        manager = manager if manager else FightManager()

        response_json = self.router.scout(
            defender_id=target_id,
        )
        manager.event(response_json, FightEvent.SCOUT, self.data)
        return response_json

    @to_model(GetBattleListModel)
    @requires_logged_in
    def get_battle_list(self, size: int = 25) -> Any:
        """Drop an ally.

        Args:
            size: The user ID of the ally.
        """
        raise NotImplementedError

    @to_model(EpicBattleFightModel)
    @requires_logged_in
    def attack_epic_battle(
        self,
        instance_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Attack an epic battle.

        Args:
            instance_id: The instance ID of the epic battle.
            manager: The event manager.
        """
        manager = manager if manager else FightManager()

        try:
            response_json = self.router.attack_epic_battle(
                instance_id=instance_id,
                equipped_item_id=self.data.equipment,
                target=1,
                stage=1,
                graceful_no_effect="false",
            )
        except FailureError as e:
            response_json = {"exception": e.__str__()}

        manager.event(response_json, FightEvent.ATTACK, self.data)
        return response_json

    @to_model(EpicBattleFightModel)
    @requires_logged_in
    def assassinate_epic_battle(
        self,
        instance_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Assassinate an epic battle.

        Args:
            instance_id: The instance ID of the epic battle.
            manager: The event manager.
        """
        manager = manager if manager else FightManager()

        try:
            response_json = self.router.assassinate_epic_battle(
                instance_id=instance_id,
                equipped_item_id=self.data.equipment,
                target=1,
                stage=1,
                graceful_no_effect="false",
            )
        except FailureError as e:
            response_json = {"exception": e.__str__()}

        manager.event(response_json, FightEvent.ASSASSINATE, self.data)
        return response_json

    @to_model(EpicBattleFightModel)
    @requires_logged_in
    def steal_epic_battle(
        self,
        instance_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Steal an epic battle.

        Args:
            instance_id: The instance ID of the epic battle.
            manager: The event manager.
        """
        manager = manager if manager else FightManager()

        try:
            response_json = self.router.steal_epic_battle(
                instance_id=instance_id,
                equipped_item_id=self.data.equipment,
                target=1,
                stage=1,
                graceful_no_effect="false",
            )
        except FailureError as e:
            response_json = {"exception": e.__str__()}

        manager.event(response_json, FightEvent.STEAL, self.data)
        return response_json

    @to_model(EpicBattleFightModel)
    @requires_logged_in
    def scout_epic_battle(
        self,
        instance_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Scout an epic battle.

        Args:
            instance_id: The instance ID of the epic battle.
            manager: The event manager.
        """
        manager = manager if manager else FightManager()

        try:
            response_json = self.router.scout_epic_battle(
                instance_id=instance_id,
                equipped_item_id=self.data.equipment,
                target=1,
                stage=1,
                graceful_no_effect="false",
            )
        except FailureError as e:
            response_json = {"exception": e.__str__()}

        manager.event(response_json, FightEvent.SCOUT, self.data)
        return response_json

    @to_model(EpicBattleFightModel)
    @requires_logged_in
    def item_epic_battle(
        self,
        instance_id: int,
        item_id: int,
        manager: Optional[FightManagerInterface[JSONType]] = None,
    ) -> Any:
        """Use an item on an epic battle.

        Args:
            instance_id: The instance ID of the epic battle.
            item_id: The ID of the item to use.
            manager: The event manager.
        """
        manager = manager if manager else FightManager()

        try:
            response_json = self.router.item_epic_battle(
                item_id=item_id,
                instance_id=instance_id,
                equipped_item_id=self.data.equipment,
                target=1,
                stage=1,
                graceful_no_effect="false",
            )
        except FailureError as e:
            response_json = {"exception": e.__str__()}

        manager.event(response_json, FightEvent.ITEM, self.data)
        return response_json

    @to_model(PurchaseLandModel)
    @requires_logged_in
    def purchase_land(
        self,
        world: int,
        location: int,
        manager: Optional[KingdomManagerInterface[JSONType]] = None,
    ) -> Any:
        """Purchase a new land.

        Args:
            world: World.
            location: Location. 2**(n-1)
            manager: The manager for handling transactions.
        """
        response_json = self.router.purchase_land(
            world=world,
            location=location,
        )
        manager = manager if manager else KingdomManager()
        manager.event(
            KingdomManagerEventInfo(
                KingdomEvent.LAND,
                response_json,
                self.data,
                world=world,
                location=location,
            ),
        )
        return response_json

    def sell_building(
        self,
        world: int,
        location: int,
        manager: Optional[KingdomManagerInterface[JSONType]] = None,
    ) -> JSONType:
        """Sell a building.

        Args:
            world (int): World.
            location (int): Location. 2**(n-1)
            manager (KingdomManagerInterface): The manager for handling transactions.
        """
        response_json = self.router.sell_building(
            world=world,
            location=location,
        )
        manager = manager if manager else KingdomManager()
        manager.event(
            KingdomManagerEventInfo(
                KingdomEvent.SALE,
                response_json,
                self.data,
                world=world,
                location=location,
            ),
        )
        return cast(JSONType, response_json)

    @to_model(UpgradeBuildingModel)
    @requires_logged_in
    def upgrade_building(
        self,
        world: int,
        location: int,
        level: int,
        use_token: str,
        manager: Optional[KingdomManagerInterface[JSONType]] = None,
    ) -> Any:
        """Upgrade a building.

        Args:
            world (int): World.
            location (int): Location. 2**(n-1)
            level (int): The desired building level.
            use_token (str): 'true' to use crestplates, 'false' to use gold.
            manager (KingdomManagerInterface): The manager for handling transactions.
        """
        response_json = self.router.upgrade_building(
            world=world,
            location=location,
            level=level,
            use_token=use_token,
        )
        manager = manager if manager else KingdomManager()
        manager.event(
            KingdomManagerEventInfo(
                KingdomEvent.UPGRADE,
                response_json,
                self.data,
                world=world,
                location=location,
                building_level=level,
            ),
        )
        return response_json

    @to_model(PurchaseBuildingModel)
    @requires_logged_in
    def purchase_building(
        self,
        world: int,
        location: int,
        building_id: int,
        use_token: str,
        manager: Optional[KingdomManagerInterface[JSONType]] = None,
    ) -> Any:
        """Purchase a new building.

        Args:
            world (int): _description_
            location (int): _description_
            building_id (int): _description_
            use_token (str): 'true' to use plates, 'false' otherwise.
            manager (KingdomManagerInterface): The manager for handling transactions.
        """
        response_json = self.router.purchase_building(
            world=world,
            location=location,
            building_id=building_id,
            use_token=use_token,
        )
        manager = manager if manager else KingdomManager()
        manager.event(
            KingdomManagerEventInfo(
                KingdomEvent.PURCHASE,
                response_json,
                self.data,
                world=world,
                location=location,
                building_id=building_id,
            ),
        )
        return response_json

    @to_model(GetMissionModel)
    @requires_logged_in
    def get_mission(self, guild_id: int) -> Any:
        """Fetch the active epic battle for the given clan.

        Args:
            guild_id (int): The clan ID.
        """
        return self.router.get_mission(
            group_id=guild_id,
        )

    @to_model(GetTargetModel)
    @requires_logged_in
    def get_target(self, instance_id: int) -> Any:
        """Fetch information on an active epic battle instance.

        Args:
            instance_id: The instance id of the epic battle.
        """
        return self.router.get_target(
            instance_id=instance_id,
            target=1,
            stage=1,
            include_initialization_info="true",
        )

    @to_model(GetGuildModel)
    @requires_logged_in
    def get_guild(self, guild_id: int) -> Any:
        """Lookup a guild."""
        return self.router.get_guild(
            guild_id=guild_id,
        )

    @to_model(GetGuildModel)
    @requires_logged_in
    def get_guild_by_name(self, name: str) -> Any:
        """Lookup a guild."""
        return self.router.get_guild_by_name(
            name=name,
        )

    @to_model(LeaveGuildModel)
    @requires_logged_in
    def leave_guild(self, guild_id: int) -> Any:
        """Leave a guild.

        # TODO: Update self.data

        Args:
            guild_id: The ID of the guild. The user must be apart of
                this guild.
        """
        return self.router.leave_guild(
            guild_id=guild_id,
        )

    @to_model(GetProgressModel)
    @requires_logged_in
    def get_event_progress(self, event_id: int) -> Any:
        """Get event progress."""
        return self.router.get_event_progress(
            event_id=event_id,
        )

    @to_model(RequestJoinModel)
    @requires_logged_in
    def request_join_clan(self, guild_id: int, *, return_profile: str = "true") -> Any:
        """Request to join a clan."""
        return self.router.request_join_clan(
            guild_id=guild_id,
            return_profile=return_profile,
        )

    @many
    @to_model(GetUserQuestHistoryModel)
    @requires_logged_in
    def get_user_quest_history(self) -> Any:
        """Get the active users quest history."""
        return self.router.get_user_quest_history()

    @to_model(GetUserQuestTaskStatesModel)
    @requires_logged_in
    def get_user_quest_task_states(
        self,
        *,
        receive_group_announcement_enabled: str = "true",
    ) -> Any:
        """Get the active users quest task states.

        Args:
            receive_group_announcement_enabled: Default: True.
        """
        return self.router.get_user_quest_task_states(
            receive_group_announcement_enabled=receive_group_announcement_enabled,
        )

    @to_model(CollectUserQuestModel)
    @requires_logged_in
    def make_questlink_selection(self, questlink_id: int, user_quest_id: int) -> Any:
        """Make a questlink selection.

        Questlinks represent options within a quest, such as Easy/Medium/Hard legends.

        Args:
            questlink_id: The canonical ID of the questlink.
            user_quest_id: The instance ID of the quest for the user.
        """
        return self.router.make_questlink_selection(
            questlink_id=questlink_id,
            user_quest_id=user_quest_id,
            add_up_to_max=False,
        )

    @to_model(StartQuestlineModel)
    @requires_logged_in
    def start_questline(self, questline_id: int) -> Any:
        """Start a questline.

        Args:
            questline_id: The questline ID to start.
        """
        return self.router.start_questline(
            questline_id=questline_id,
        )

    @to_model(CollectUserQuestModel)
    @requires_logged_in
    def collect_user_quest(self, quest_id: int, user_quest_id: int) -> Any:
        """Collect a questline.

        Args:
            quest_id: The ID of the quest to collect.
            user_quest_id: The ID of the questline containing the quest.
        """
        return self.router.collect_user_quest(
            quest_id=quest_id,
            user_quest_id=user_quest_id,
        )

    @to_model(EnchantModel)
    @requires_logged_in
    def enchant_item(
        self,
        item_id: int,
        upgrade_id: int,
        world: int,
        location: int,
    ) -> Any:
        """Enchant an item.

        Args:
            item_id: The ID of the item to enchant.
            upgrade_id: A special value found from the TechTree at
                        optionals_json.upgrade_map.conversion_id.
            world: 0 if the item is not equipped, 1 if the item is equipped.
            location: 0 if the item is not equipped, location (1-12) if the item
                      is equipped.
        """
        return self.router.enchant_item(
            item_id=item_id,
            upgrade_id=upgrade_id,
            world=world,
            location=location,
        )

    @to_model(TransmuteModel)
    @requires_logged_in
    def transmute_item(self, item_id: int, world: int, location: int) -> Any:
        """Transmute an item."""
        return self.router.transmute_item(
            item_id=item_id,
            world=world,
            location=location,
            count=1,
        )

    @many
    @to_model(HistoryUserRewardsModel)
    @requires_logged_in
    def history_user_rewards(self) -> Any:
        """Get the reward inbox history.

        Returns a list of previously collected rewards from the reward inbox.
        """
        return self.router.history_user_rewards()

    @to_model(CurrentUserRewardsModel)
    @requires_logged_in
    def current_user_rewards(self) -> Any:
        """Get the current reward inbox rewards."""
        return self.router.current_user_rewards()

    @to_model(CollectUserRewardModel)
    @requires_logged_in
    def collect_user_reward(self, reward_inbox_id: int) -> Any:
        """Collect a reward from the reward inbox.

        Args:
            reward_inbox_id: The ID of the reward inbox.
        """
        return self.router.collect_user_reward(
            reward_inbox_id=reward_inbox_id,
            add_up_to_max=True,
        )

    @to_model(OpenBoxModel)
    @requires_logged_in
    def open_box(self, item_id: int) -> Any:
        """Open a box.

        Args:
            item_id: The ID of the box.
        """
        return self.router.open_box(
            client_time=int(time.time()),
            item_id=item_id,
        )

    @to_model(GetCompetitionGameStateModel)
    @requires_logged_in
    def get_competition_game_state(self) -> Any:
        """Get the users competition progress."""
        return self.router.get_competition_game_state()

    @to_model(CollectCompetitionRewardsModel)
    @requires_logged_in
    def collect_competition_rewards(
        self,
        competition_instance_id: int,
        level: int,
    ) -> Any:
        """Collect a competition.

        Note: If multiple levels of a competition are available to collect, they must be
        collected individually in *ascending* order.

        Args:
            competition_instance_id: The user instance ID of the competition.
            level: The level of the competition.
        """
        return self.router.collect_competition_rewards(
            add_up_to_max=False,
            competition_instance_id=competition_instance_id,
            level=level,
            participant_id=self.data.user_id,
        )

    @requires_logged_in
    def get_follower_count(self) -> int:
        """Get the number of followed accounts.

        Returns:
            int: Number of followed accounts.
        """
        return self.router.get_follower_count()

    @requires_logged_in
    def get_settings(self) -> list[Any]:
        """Get a list of notification settings.

        Returns:
            list: List of unknown notification settingobjects.
        """
        return self.router.get_settings()

    @many
    @to_model(GetProductsModel)
    @requires_logged_in
    def get_products(self) -> Any:
        """Get products available for purchase.

        Returns:

        """
        return self.router.get_products(
            package_name="ata.squid.kaw",
            has_batch_processing=True,
        )

    @requires_logged_in
    def set_notices_last_viewed_id(self, last_viewed_id: int) -> bool:
        """Update the server with the ID of the last viewed newsfeed message.

        Args:
            last_viewed_id (int): The ID of the last viewed message.

        Returns:
            bool: True if success.
        """
        return self.router.set_notices_last_viewed_id(
            last_viewed_id=last_viewed_id,
        )

    @requires_logged_in
    def set_last_viewed_world(self, world: int) -> bool:
        """Update the server with the ID of the last viewed world.

        TODO: Validate worlds.

        Args:
            world (int): The ID of the last viewed world.

        Returns:
            bool: True if success.
        """
        return self.router.set_last_viewed_world(
            world=world,
        )

    @requires_logged_in
    def set_showcase_prefs(
        self,
        showcase_filter: ShowcaseFilterType,
        showcase_sort: ShowcaseSortOrder,
        *,
        showcase_sort_order_increasing: bool,
    ) -> None:
        """Update the users showcase filters.

        TODO: Validate filters.

        Args:
            showcase_filter (int): The showcase filter.
            showcase_sort (int): The showcase sort.
            showcase_sort_order_increasing (bool): True if the sort order is increasing.

        Returns:
            None.
        """
        return self.router.set_showcase_prefs(
            showcase_filter=showcase_filter.value,
            showcase_sort=showcase_sort.value,
            showcase_sort_order_increasing=showcase_sort_order_increasing,
        )

    @many
    @to_model(GetWallPostsModel)
    @requires_logged_in
    def get_wall_posts(self) -> Any:
        """Get the users latest wall posts.

        Returns:
            None.
        """
        if not self.data.user_id:
            raise ValueError("User ID is not set.")

        return self.router.get_wall_posts(
            comment_user_id=self.data.user_id,
            limit=50,
        )

    @many
    @to_model(GetFriendsModel)
    @requires_logged_in
    def get_friends(self, offset: int = 0) -> Any:
        """Get the users friends.

        Args:
            offset (int, optional): The offset. Defaults to 0.

        Returns:
            list[Friends]: A list of the users friends.
        """
        return self.router.get_friends(
            offset=offset,
            limit=50,
        )

    @to_model(GetPrivateMessagePreviewModel)
    @requires_logged_in
    def get_private_message_preview(self) -> Any:
        """Get the latest inbox messages for a user.

        Returns:
            GetPrivateMessagePreviewModel: The message preview response.
        """
        return self.router.get_private_message_preview(
            version=1.1,
            limit=50,
        )

    @requires_logged_in
    def get_message_unread_count(self) -> int:
        """Get the number of unread messages.

        Returns:
            int: The number of unread messages.
        """
        return self.router.get_message_unread_count(
            receive_group_announcement_enabled=True,
        )

    # TODO: Define headers in the schema securitySchema.
    def get_headers(self) -> Headers:
        """Generate the HTTP headers for each request.

        Generates the Android HTTP headers which includes application specific headers
        for authentication.

        `user-agent` is defined as a string who's specification is
        'kawdroid/<client_version>', where 'kawdroid' is the application specific
        android identifier and client version is discovered within the games metadata.

        'client_version' is set in the context configuration file of the package.

        Request authorization uses the 'Authorization' header where the value is
        'Bearer <access_token>'.

        The 'Authorization' header is NOT included in the initial calls to /oauth, which
        uses username and password or refresh token style authentication. Subsequent
        requests are authenticated by using this header.

        Returns
            dict: The HTTP headers.
        """
        user_agent = f"kawdroid/{self.context.config.kaw.android.client_version}"
        headers: Headers = {
            "Content-Type": "application/x-www-form-urlencoded;charset=utf-8",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "Accept-Language": "en-US",
            "user-agent": user_agent,
            "Host": "api.kingdomsatwar.com:443",
            "Connection": "Keep-Alive",
        }
        return headers

    def get_headers_auth(self) -> AuthHeaders:
        """Generates the HTTP request headers with authentication.

        The authentication header is as follows:

            Authorization: Bearer <OAuth Access Token>
        """
        headers: Headers = self.get_headers()
        if not self.get_access_token():
            raise AuthorizationError(AUTH_ERROR_MSG)
        auth_headers = {
            **headers,
            "Authorization": f"Bearer {self.get_access_token()}",
        }
        return cast(AuthHeaders, auth_headers)

    def get_access_token(self) -> Union[str, None]:
        """Get the OAuth access token attached to this user."""
        return self.data.access_token

    def get_refresh_token(self) -> Union[str, None]:
        """Get the OAuth refresh token attached to this user."""
        return self.data.refresh_token

    def get_email(self) -> str:
        """Get the email attached to this user."""
        return self.email

    def get_password(self) -> str:
        """Get the password attached to this user."""
        return self.password

    def get_proxy(self) -> str | None:
        """Get the proxy attached to this user, or None for a direct connection."""
        return self.proxy

    def __str__(self) -> str:
        """Return the custom class descriptor appropriate for logging.

        Generates a string representation of the class which looks like:

        `email:password:proxy`
        """
        return f"{self.email}:{self.password}:{self.proxy}"
