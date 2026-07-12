"""Callback utilities.

Example Callback:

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
```
"""

from concurrent.futures import Future
from typing import Protocol, TypeVar

from kaw.exceptions import FailureError

T = TypeVar("T")
T_contra = TypeVar("T_contra", contravariant=True)


class Callback(Protocol[T_contra]):
    """Interface for callbacks."""

    def on_success(self, response: T_contra) -> None:
        """On success handler."""

    def on_failure(self, message: str) -> None:
        """On failure handler."""

    def on_error(self, error: Exception) -> None:
        """On error handler."""


class ThreadCallbackWrapper:
    """Coerce a synchronous "Callback" object into an async thread-compatible callback.

    The callback will be registered as a callback on the future when the
    job is submitted to the ThreadPoolExecutor. When the future completes,
    the callback is then called with the future as its only argument.
    """

    def __init__(self, callback: Callback) -> None:
        self.callback = callback

    def __call__(self, future: Future[T]) -> None:
        """Invoke the wrapper with the ThreadPoolExecutor future.

        Args:
            future: The Future for the task.
        """
        if not future.done():
            raise RuntimeError(
                "add_done_callback was called with an incomplete future.",
            )
        try:
            # Despite the fact that we know the future is complete,
            # let's call result() with a short timeout, just in case.
            # If the timeout is exceeded, a TimeoutError is raised, which
            # will trigger the callbacks on_error.
            response = future.result(timeout=1)
        except FailureError as e:
            return self.callback.on_failure(e.__str__())
        except Exception as e:  # noqa: BLE001
            return self.callback.on_error(e)
        else:
            return self.callback.on_success(response)
