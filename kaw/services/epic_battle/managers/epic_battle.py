from enum import Enum, IntEnum, auto
from random import shuffle
from typing import TYPE_CHECKING, Any, Optional, TypedDict

from kaw.common import combine_flags
from kaw.exceptions import (
    IncorrectActionError,
    InvalidItemError,
    InvalidRequestError,
    NotEnoughUnitsError,
    SessionExpiredError,
)
from kaw.structs import SPY_ACTIONS, TROOP_ACTIONS, FightEvent

from ._random import ActionRandomizer, Randomizer
from .manager import Manager

if TYPE_CHECKING:
    from kaw.models import EpicBattleFightModel


class ActionState(str, Enum):
    STOP = 0
    """Arbitrarily terminates the unload when this status is received."""

    ERROR = 1
    """An error occurred, the unload is terminated."""

    REGEN = 2
    """The account has no troops / spies remaining and the next action type is attempted."""

    WRONG_ACTION = 3
    """Incorrect action. The next action type is attempted."""

    SUCCESS = 4
    """Successful action. Repeats until another status is received."""

    FAIL = 5
    """Failed action. Repeats until another status is received."""


class UnloadModifiers(IntEnum):
    @staticmethod
    def _generate_next_value_(_name, _start, count, _last_value):
        return 2**count

    RANDOM = auto()
    """Randomizes quantity of actions done when unloading"""

    ATTACK_ONLY = auto()
    """Exclusively uses troops when unloading"""

    SPIES_ONLY = auto()
    """Exclusively uses spies when unloading"""


EXCEPTION_ACTIONS = {
    InvalidItemError: ActionState.ERROR,
    SessionExpiredError: ActionState.ERROR,
    NotEnoughUnitsError: ActionState.REGEN,
    InvalidRequestError: ActionState.ERROR,
    IncorrectActionError: ActionState.WRONG_ACTION,
}


class EpicBattleProgressState(TypedDict):
    main_bar_percent: str
    phase: str


class EpicBattleManager(Manager):
    # We assume the user is already logged in.

    def do_action(self, event: FightEvent, *args: Any) -> ActionState:
        """Perform an epic battle fight action.

        Args:
            action:
            kwargs:

        Returns:
            ActionState: The state of the action.
        """
        ACTIONS = {
            FightEvent.ATTACK: self.attack_epic_battle,
            FightEvent.ASSASSINATE: self.assassinate_epic_battle,
            FightEvent.SCOUT: self.scout_epic_battle,
            FightEvent.STEAL: self.steal_epic_battle,
        }

        model: EpicBattleFightModel

        action = ACTIONS[event]

        try:
            model = action(*args)
        except (
            InvalidItemError,
            SessionExpiredError,
            NotEnoughUnitsError,
            InvalidRequestError,
            IncorrectActionError,
        ) as e:
            reason = e.args[0]

            self.log(
                details=f"Exception performing {str(event.value).title()}: {reason}",
                action=event,
                reason=reason,
            )

            if status := EXCEPTION_ACTIONS.get(e.__class__):
                return status

            raise Exception(f"Exception performing action. Unknown response: {e}")

        self.log(
            details=f"{event.title()} {'Success.' if ActionState.SUCCESS else 'Failed.'}",
        )

        return ActionState.SUCCESS if model.won else ActionState.FAIL

    def get_mission_name(self) -> str | None:
        """Get the name of the active mission in the users clan.

        Returns:
            str: The name of the epic battle, if exists, otherwise None.
        """
        if not self.user.data.guild_id:
            self.log(
                details="User is not in a clan.",
            )
            return None
        model = self.get_mission(self.user.data.guild_id)
        self.log(
            details=f"Active Epic Battle: {model.title}",
            clan=self.user.data.guild_name,
        )
        return model.title

    def get_epic_battle_instance(self) -> int | None:
        if not self.user.data.guild_id:
            self.log(
                details="User is not in a clan.",
            )
            return None
        model = self.get_guild(self.user.data.guild_id)
        if not model.guild.instance or not model.guild.instance.id:
            self.log(
                details="No active epic battle",
                clan=self.user.data.guild_name,
            )
            return None
        return model.guild.instance.id

    def get_epic_battle_state(self) -> EpicBattleProgressState | None:
        instance_id = self.get_epic_battle_instance()
        if not instance_id:
            return None
        model = self.get_target(instance_id)
        main_bar_percent = round(
            (model.meters.health.current / model.meters.health.max) * 100,
            0,
        )
        main_bar = f"{main_bar_percent}%"
        self.log(
            details="Epic Battle State",
            main_bar_percent=main_bar,
            phase=model.status,
        )
        return EpicBattleProgressState(
            main_bar_percent=main_bar,
            phase=model.status,
        )

    def _handle_action_and_status(
        self,
        instance_id: int,
        actions: list[FightEvent],
        randomizer: Optional[Randomizer] = None,
    ):
        for action in actions:
            while True:
                status = self.do_action(action, instance_id)
                self.sleep_random_short()
                if status in (ActionState.SUCCESS, ActionState.FAIL):
                    if randomizer and not randomizer.should_continue():
                        return
                    continue
                if status in (ActionState.ERROR, ActionState.STOP):
                    return
                if status in (ActionState.WRONG_ACTION):
                    break
                if status in (ActionState.REGEN):
                    return
            self.sleep_random()

    def unload(self, instance_id: int, modifiers: int) -> None:
        """Unload troops and spies on the epic battle.

        Does not perform item actions.

        Args:
            instance_id: The instance ID of the epic battle.
            modifiers: Modifies the behavior of unloading on the epic battle.

        Returns:
            None.
        """
        selected_actions: list[list[FightEvent]] = []

        randomizer = None

        if modifiers & UnloadModifiers.ATTACK_ONLY:
            selected_actions.append(TROOP_ACTIONS)
        elif modifiers & UnloadModifiers.SPIES_ONLY:
            selected_actions.append(SPY_ACTIONS)
        else:
            selected_actions += [TROOP_ACTIONS, SPY_ACTIONS]
        if modifiers & UnloadModifiers.RANDOM:
            randomizer = ActionRandomizer()

        shuffle(selected_actions)
        for actions in selected_actions:
            self._handle_action_and_status(instance_id, actions, randomizer)
            self.sleep_random()

    def go(self, modifiers: Optional[list[UnloadModifiers]] = None) -> None:
        """Run the manager.

        The KaW app performs the following actions in the following order,
        which are replicated below:

        1. On login, queries /get_mission.
        2. When the user clicks the epic battle icon
           at the center of the screen, /get_guild and
           then /get_target is queried.
        """
        self.log("Checking for an active Epic Battle.")
        flag = combine_flags(modifiers) if modifiers else 0
        mission_name = self.get_mission_name()
        if not mission_name:
            return None
        instance_id = self.get_epic_battle_instance()
        if not instance_id:
            return None
        state = self.get_epic_battle_state()
        self.log("Unloading on the Epic Battle.")
        return self.unload(instance_id, flag)
