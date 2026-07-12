"""Client providing support for a callback model.

Example using the Synchronous executor:

```python
class MyEnchantCallback:
    @staticmethod
    def on success(user: User, response: JSONType) -> None:
        if "user_item_updates" in response:
            # Update items.
            user.update_items(response["user_item_updates"])

    @staticmethod
    def on_failure(message: str):
        return

    @staticmethod
    def on_error(error: Exception):
        # Do nothing.
        pass

client = RemoteClient()

client.call(
    function=self.user.enchant_item,
    callback=MyEnchantCallback,
    item_id=123456,
    to_level=4,
    with_arg=True,
)
```

Example using the Asynchronous thread executor:

```python
from kaw.executor import ThreadExecutor

client = RemoteClient(executor=ThreadExecutor())

client.call(
    function=self.user.enchant_item,
    callback=MyEnchantCallback,
    item_id=123456,
    to_level=4,
    with_arg=True,
)
```

In the above example, the function will be invoked asynchronously
on a thread from the thread pool, and the callback will be called
when the thread completes.
"""

from concurrent.futures import Future, as_completed

from typing import (
    Callable,
    Generator,
    Literal,
    Optional,
    ParamSpec,
    TypeVar,
    TypeVarTuple,
)

from kaw.concurrency.callback import Callback
from kaw.concurrency.executor import Executor, SynchronousExecutor

T = TypeVar("T")
Ts = TypeVarTuple("Ts")
P = ParamSpec("P")


class RemoteClient:
    """A client for dispatching requests with callbacks.

    Example Usage:

        class MyEnchantCallback:
            @staticmethod
            def on success(user: User, response: JSONType) -> None:
                if "user_item_updates" in response:
                    # Update items.
                    user.update_items(response["user_item_updates"])

            @staticmethod
            def on_failure(message: str):
                return

            @staticmethod
            def on_error(error: Exception):
                # Do nothing.
                pass

        client = RemoteClient()

        client.call(
            function=self.user.enchant_item,
            callback=MyEnchantCallback,
            item_id=123456,
            to_level=4,
            with_arg=True,
        )
    """

    def __init__(self, executor: Optional[Executor] = None) -> None:
        """Initialize a new RemoteClient instance.

        Args:
            executor: The executor to use to resolve jobs.
        """
        if executor is None:
            executor = SynchronousExecutor()

        self.executor = executor

    def call(
        self,
        function: Callable[P, T],
        callback: Callback,
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> Future | Literal[False]:
        """Execute the function.

        Args:
            function: The function to execute.
            callback: The callback to invoke post-execution.
            args: None.
            kwargs: The arguments to function.

        Returns:
            Calls and returns the result of the appropriate callback handler.
        """
        future = self.executor.submit(function, callback, *args, **kwargs)
        return future

    def calls(
        self,
        function: Callable[[*Ts], T],
        callback: Optional[Callback],
        args: Optional[list[tuple[*Ts]]] = None,
    ) -> Generator[T, None, None]:
        """Submit multiple jobs to the executor and block until they complete."""
        if args is None:
            args = []

        futures = []

        for arg in args:
            future = self.executor.submit(function, callback, *arg)
            if future:
                futures.append(future)

        for future in as_completed(futures):
            yield future.result()
