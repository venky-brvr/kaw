"""Job executors.

Provides both synchronous and asynchronous job execution.

# TODO: Asyncio support.
"""

from concurrent.futures import Future, ThreadPoolExecutor
from typing import Callable, Literal, Optional, ParamSpec, Protocol, TypeVar

from kaw.concurrency.callback import Callback, ThreadCallbackWrapper
from kaw.exceptions import FailureError

T = TypeVar("T")
P = ParamSpec("P")


class Executor(Protocol):
    """Interface for executors."""

    def submit(
        self,
        function: Callable[P, T],
        callback: Optional[Callback[T]],
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> Future[T]:
        """Submit a job to the executor."""
        ...


class SynchronousExecutor(Executor):
    """Execute jobs synchronously."""

    def submit(
        self,
        function: Callable[P, T],
        callback: Optional[Callback[T]],
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> Future | Literal[False]:
        """Submit a job to the executor and wait for it to complete.

        Args:
            function: The function to execute.
            callback: The callback function.
            args: None.
            kwargs: The keyword arguments to forward to the function call.

        Returns:
            Future: The completed future.
        """
        # Wrap the request in a Future, and complete it immediately.
        _future = Future()

        if not _future.set_running_or_notify_cancel():
            return False

        try:
            response = function(*args, **kwargs)
        except FailureError as e:
            if callback:
                callback.on_failure(e.__str__())
        except Exception as e:  # noqa: BLE001
            _future.set_exception(e)
            if callback:
                callback.on_error(e)
        else:
            _future.set_result(response)
            if callback:
                callback.on_success(response)
        return _future


class ThreadExecutor(Executor):
    """Execute jobs asynchronously."""

    def __init__(self, max_workers: int) -> None:
        self.pool = ThreadPoolExecutor(
            max_workers=max_workers,
            thread_name_prefix="Thread",
        )

    def submit(
        self,
        function: Callable[P, T],
        callback: Optional[Callback[T]],
        *args: P.args,
        **kwargs: P.kwargs,
    ) -> Future:
        """Submit a job to the executor and execute it on a new thread.

        When the future completes, the registered callbacks are dispatched based
        on the status of the request.
        """
        future = self.pool.submit(function, *args, **kwargs)
        if callback:
            wrapped_callback = ThreadCallbackWrapper(callback)
            future.add_done_callback(wrapped_callback)
        return future
