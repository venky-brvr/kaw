# Concurrency

A namespace subpackage for concurrency models.

The following concurrency models are currently supported:

- Synchronously
- Threads
- *TODO* Async (Asyncio)

Which can be used with the following patterns:

- Callbacks

## Callbacks

A `Callback` must adhere to the `Callback` protocol:

```python
class Callback(Protocol[T_contra]):
    """Interface for callbacks."""

    @staticmethod
    def on_success(response: T_contra) -> None:
        """On success handler."""

    @staticmethod
    def on_failure(message: str) -> None:
        """On failure handler."""

    @staticmethod
    def on_error(error: Exception) -> None:
        """On error handler."""
```

When a task terminates, the associated callback function is invoked:

- `on_success()` if the task completed successfully.
- `on_failure()` if the response contains an "exception" key, which is a special key in the API.
- `on_error()` if the task raised an Exception.

For instance:

```python
class MyEnchantCallback:
    def __init__(self, user):
        self.user = user

    def on_success(response: EnchantModel) -> None:
        if response.user_item_updates:
            # Update items.
            self.user.update_items(response.user_item_updates)

    def on_failure(message: str):
        return

    def on_error(error: Exception):
        # Do nothing.
        pass
```

## Synchronous Callbacks

Synchronous callbacks will block and wait for the task to finish
executing before invoking the callback.

```python
from kaw.concurrency import RemoteClient

class MyEnchantCallback:
    def __init__(self, user):
        self.user = user

    def on_success(response: EnchantModel) -> None:
        if response.user_item_updates:
            # Update items.
            self.user.update_items(response.user_item_updates)

    def on_failure(message: str):
        return

    def on_error(error: Exception):
        # Do nothing.
        pass

# The default executor is the SynchronousExecutor.
client = RemoteClient()

client.call(
    function=self.user.enchant_item,
    callback=MyEnchantCallback(self.user),
    item_id=123456,
    to_level=4,
    with_arg=True,
)
```

## Thread Async Callbacks

```python
from kaw import AccountPool
from kaw.concurrency import RemoteClient, ThreadExecutor

class MyEnchantCallback:
    def __init__(self, user):
        self.user = user

    def on_success(response: EnchantModel) -> None:
        if response.user_item_updates:
            # Update items.
            self.user.update_items(response.user_item_updates)

    def on_failure(message: str):
        return

    def on_error(error: Exception):
        # Do nothing.
        pass

# Initialize your pool of accounts.
pool = AccountPool("accounts.json", "context.yaml")

# Initialize the Thread Executor.
executor = ThreadExecutor(max_workers=5)

# Instruct the RemoteClient to use the Thread Executor to
# execute its tasks.
client = RemoteClient(executor=executor)

# Submit batches to be delegated to threads, where the
# batch size is the # max workers.
for batch in pool.batch(size=5):
    arguments = [[account, 0] for account in batch]
    client.calls(function=equipment_service.enchant, callback=MyEnchantCallback(), args=arguments)
```