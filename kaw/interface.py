"""Interfaces."""

from abc import ABC, abstractmethod
from typing import Generic, Optional, TypeVar

from .structs import FightEvent, KingdomEvent, UserData

T = TypeVar("T")


class FightManagerInterface(ABC, Generic[T]):
    """Interface for handling PvP related events.

    Custom managers can be configured by implementing this interface. An `event`
    is recorded whenever a `User` performs a PvP action.
    """

    @abstractmethod
    def event(
        self,
        response: T,
        source: Optional[FightEvent] = None,
        data: Optional[UserData] = None,
    ) -> None:
        """Handle the fight event."""
        ...


U = TypeVar("U")


class KingdomManagerEventInfo(Generic[U]):
    """The information associated with each kingdom event."""

    def __init__(
        self,
        source: KingdomEvent,
        response: U,
        data: UserData,
        *,
        world: int,
        location: int,
        building_id: Optional[int] = None,
        building_level: Optional[int] = None,
    ) -> None:
        self.response = response
        self.source = source
        self.data = data
        self.world = world
        self.location = location
        self.building_id = building_id
        self.building_level = building_level


class KingdomManagerInterface(ABC, Generic[U]):
    """Interface for handling kindom related events.

    Generally, this pertains to events that cause changes to the kingdoms state, like
    building purchases/sales/upgrades and land purchases.

    Custom managers can be configured by implementing this interface. An `event`
    is recorded whenever a `User` performs a kingdom action.
    """

    @abstractmethod
    def event(self, info: KingdomManagerEventInfo[U]) -> None:
        """Handle the kingdom event."""
        ...


class KingdomManagerEventInterface(ABC, Generic[U]):
    """Event interface for Kingdom Managers."""

    @abstractmethod
    def execute(self, info: KingdomManagerEventInfo[U]) -> None:
        """Execute the action."""
        ...
