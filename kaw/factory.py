"""User factory.

To register a custom subclass of "User", you can do the following:

class CustomUser(User):
    _id = "custom_id"

    ...

factory = UserFactory()
factory.register("custom_id", CustomUser)

pool = AccountPool('./to/config', './to/context', factory=factory)

The pool can then construct CustomUser objects for each of your accounts marked as being
of "type": "custom_id" in your account configuration file.
"""

import inspect
from typing import Any, Dict, Type, TypeGuard, Unpack

from . import user
from .factory_interface import CreateKwargs, FactoryInterface
from .user import User

# TODO: Update all docstrings.


class UserFactory(FactoryInterface[User]):
    """Factory Registry.

    Serves as a central registry for creating user objects of different
    types.
    """

    def __init__(self) -> None:
        self.registry: Dict[str, Type[User]] = {}
        self.discover()

    def discover(self) -> None:
        """Discover objects in 'user.py' and register them with the factory.

        Objects are discovered based on two criteria:
            1. The object is the 'User' object itself.
            2. The object is a subclass of the 'User' object.

        Any subclasses of the 'User' object must override 'id_'.
        """

        def predicate(member_object: Any) -> TypeGuard[Type[User]]:  # noqa: ANN401
            if not inspect.isclass(member_object):
                return False
            if member_object is User:
                return True
            return bool(issubclass(member_object, User))

        members = inspect.getmembers(user, predicate)
        for _, member_object in members:
            if member_object not in self.registry.values():
                id_ = member_object.id_
                if id_ in self.registry:
                    raise ValueError("a subclass of User does not override `id_`.")
                self.register(id_, member_object)

    def register(self, id_: str, cls: Type[User]) -> None:
        """Register the class 'cls' with a lookup id of 'id'.

        Args:
        ----
            id_ (str): Lookup id for cls.
            cls (object): Class to register.
        """
        self.registry[id_] = cls

    def create(self, **kwargs: Unpack[CreateKwargs]) -> User:
        """Fetch and create a class from the registry.

        Args:
            kwargs: Account metadata.

        Returns:
            object: Class.
        """
        context = kwargs["context"]
        config = kwargs["config"].model_dump()
        id_ = config.pop("type")
        obj = self.registry[id_]
        return obj(context=context, **config)
