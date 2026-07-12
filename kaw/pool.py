"""Pool objects for managing groups of accounts.

A pool is a group of "User" objects, and can be initialized directly from an account
configuration file.

The pool simulates a list, and thus can be iterated over and indexed in to. The pool is
also queryable such that you can easily select an account based on a simple query like
"account with the lowest current event items".

Examples:
'''python
from pool import AccountPool

# Iterate over the pool.
pool = AccountPool('account.config.json', 'auth.context.yaml')
for account in pool:
    r = account.login()

    if not r.guild_info.guild_name:
        r = account.request_join(account.data.home_guild_name)

# Index into the pool.
account = pool[0]

# Select an account by email.
account = pool.query("email", "example@gmail.com")

# Select all accounts in the clan "Knights in Pyjamas".
accounts = pool.query_data("guild_name", "Knights in Pyjamas")

# Sort all accounts by gold count.
accounts = pool.sort("gold")

# Select the account with the lowest number of current event items.
account = pool.sort("event_items")[0]
'''
"""

import logging
import os
from operator import attrgetter
from queue import Queue
from typing import Any, Generator, Iterator, List, Optional, Self, Union, Unpack

from .config import (
    AccountConfig,
    AccountConfigJSON,
    AccountConfigYAML,
    get_auth_context,
)
from .factory import UserFactory
from .factory_interface import CreateKwargs, FactoryInterface
from .structs import AccountType, UserDataAttribute
from .user import User, UserAttribute

logger = logging.getLogger(__name__)


class Pool:
    """Pool base-class."""

    def __init__(
        self,
        config_path: Union[str, os.PathLike[str]],
        context_path: Optional[Union[str, os.PathLike[str]]] = None,
        factory: Optional[FactoryInterface[User]] = None,
        loader: type[AccountConfig] = AccountConfigJSON,
    ) -> None:
        """Initialize the pool.

        Args:
            config_path: Path to the account configuration file.
            context_path: Path to the context file.
            factory: A factory which may override the behavior of the default factory.
            loader: The type of config loader to use.
        """
        self.pool: List[User] = []
        self.context = get_auth_context(context_path)
        self.factory = factory or UserFactory()
        self.loader = loader
        self.config = self.loader(config_path)

    def load(self) -> None:
        """Create and load objects into the pool.

        Account data is forwarded to the factory and the
        corresponding objects are created. By default, the
        `UserFactory` is used to create `User` objects. This
        behavior may be overwritten by specifying a different
        implementation of the factory.
        """
        for config in self.config.get_accounts():
            self.build(context=self.context, config=config)

    @classmethod
    def from_json(
        cls: type["Pool"],
        config_path: Union[str, os.PathLike[str]],
        context_path: Optional[Union[str, os.PathLike[str]]] = None,
        factory: Optional[FactoryInterface[User]] = None,
    ) -> Self:
        """Create and return a Pool instance from a JSON file.

        Args:
            config_path: The path to the account configuration file.
            context_path: The path to the authentication context file.
            factory: The factory object to use.
        """
        pool = cls(config_path, context_path, factory, loader=AccountConfigJSON)
        pool.load()
        return pool

    @classmethod
    def from_yaml(
        cls: type["Pool"],
        config_path: Union[str, os.PathLike[str]],
        context_path: Optional[Union[str, os.PathLike[str]]] = None,
        factory: Optional[FactoryInterface[User]] = None,
    ) -> Self:
        """Create and return a Pool instance from A YAML file.

        Args:
            config_path: The path to the account configuration file.
            context_path: The path to the authentication context file.
            factory: The factory object to use.
        """
        pool = cls(config_path, context_path, factory, loader=AccountConfigYAML)
        pool.load()
        return pool

    def build(self, **kwargs: Unpack[CreateKwargs]) -> None:
        """Initialize an account using the factory and add it to the pool.

        Args:
            kwargs: Requires "context" and "config" keywords.
        """
        account = self.factory.create(**kwargs)
        self.pool.append(account)

    def batch(self, size: int) -> Generator[List[User], None, None]:
        """Yield batches of accounts from the pool of size "size".

        Args:
            size: The number of accounts to yield in each batch.

        Returns:
            Generator: Size batch of accounts.
        """
        for i in range(0, len(self.pool), size):
            end = min(i + size, len(self.pool))
            yield self.pool[i:end]

    def __str__(self) -> str:
        """Return a string representation of the contents of the pool.

        Returns:
            str: Pool["example@gmail.com", "example2@gmail.com"...]
        """
        return f"Pool[{', '.join(obj.email for obj in self.pool)}]"

    def __contains__(self, _object: Any) -> bool:
        """Check if an item is in the pool.

        Ie: `account in pool`

        Args:
            _object: Any.

        Returns:
            bool: True if the item is in the pool, False otherwise.
        """
        return _object in self.pool

    def __iter__(self) -> Iterator[User]:
        """Return an iterator over the accounts in the pool.

        Yields:
            iter: Accounts in the pool.
        """
        yield from self.pool

    def __getitem__(self, _index: int) -> User:
        """Get an item from the pool by index."""
        return self.pool[_index]

    def __len__(self) -> int:
        """Return the current size of the pool.

        Ie: `len(pool)`

        Returns:
            int: Current size of the pool.
        """
        return len(self.pool)

    def __bool__(self) -> bool:
        """Truthiness.

        Ie: `if pool` | `bool(pool)`

        Returns:
            bool: True if the pool is not empty, False otherwise.
        """
        return bool(self.pool)


class AccountPool(Pool):
    """Implements various methods for querying the accounts."""

    def _query(self, attr: str, val: Any) -> List[User]:
        """Query the pool for attributes equal to the requested value.

        Args:
            attr: The attribute to query.
            val: The value of the attribute to query for.
        """
        lookup = attrgetter(attr)
        return list(filter(lambda x: lookup(x) == val, self.pool))

    def query(self, attr: UserAttribute, val: Any) -> List[User]:
        """Query the pool for attributes equal to the requested value.

        Example query:
            pool.query("_id", "pvp")

        Args:
            attr: The attribute to query.
            val: The value of the attribute to query for.
        """
        return self._query(attr, val)

    def query_data(self, attr: UserDataAttribute, val: Any) -> List[User]:
        """Query the UserData of each object in the pool.

        Args:
            attr: The UserData attribute to query.
            val: The value of the attribute to query for.
        """
        return self._query(f"data.{attr}", val)

    def sort(self, attr: UserDataAttribute, *, reverse: bool = False) -> List[User]:
        """Sort objects in the pool by data attribute.

        Returns a sorted list of objects in the pool.
        Sorting uses the attribute value as it's key.
        By default, sorting is done in ascending order.

        Args:
            attr (str): Attribute to sort by.
            reverse (bool, optional): Sort in reverse order. Defaults to False.
        """
        lookup = attrgetter(f"data.{attr}")
        sorted_objs = sorted(self.pool, key=lambda x: lookup(x), reverse=reverse)
        return sorted_objs

    def group(self, account_type: AccountType) -> List[User]:
        """Return a group of accounts from the pool by type.

        Args:
            account_type: Account type.
        """
        return self.query("id_", account_type)

    def find(self, k: str) -> User:
        """Lookup an account by email.

        Ie: account = pool['example@gmail.com']

        Args:
            k: Email.
        """
        return self.query("email", k)[0]


class ReservePool(Pool):
    """Thread-safe pool with blocking access to resources.

    Intended to enable the pool to be shared across threads in places
    that require conurrent access to resources like the LINE bot.
    """

    def __init__(
        self,
        config_path: Union[str, os.PathLike[str]],
        context_path: Union[str, os.PathLike[str]],
        factory: Optional[UserFactory] = None,
    ) -> None:
        super().__init__(config_path, context_path, factory)
        self.__queue = Queue[User]()

    def build(self, **kwargs: Unpack[CreateKwargs]) -> None:
        """Initialize an account using the factory and add it to the pool.

        Args:
            kwargs: Requires "context" and "config" keywords.
        """
        account = self.factory.create(**kwargs)
        self.pool.append(account)
        self.__queue.put(account)

    def __getattr__(self, name: str) -> Any:
        """Re-route any requests to the Queue.

        Args:
            name: The queue attribute.
        """
        return getattr(self.__queue, name)


class MultiprocessReservePool(AccountPool):
    """Same, but with multiprocessing.Queue."""
