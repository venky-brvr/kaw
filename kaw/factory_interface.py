"""Factory interface."""

from abc import ABC, abstractmethod
from typing import Generic, Type, TypedDict, TypeVar, Unpack

from .config import AuthContext, UserConfigModel
from .session import OAuthSession


class CreateKwargs(TypedDict):
    """Required keyword arguments for creating an object using the factory."""

    context: AuthContext
    config: UserConfigModel


T = TypeVar("T", bound=OAuthSession)


class FactoryInterface(ABC, Generic[T]):
    """Factory interface."""

    @abstractmethod
    def __init__(self) -> None: ...

    @abstractmethod
    def register(self, id_: str, cls: Type[T]) -> None:
        """Register the class 'cls' with a lookup id of 'id'."""

    @abstractmethod
    def create(self, **kwargs: Unpack[CreateKwargs]) -> T:
        """Instantiate the requested object."""
        ...
