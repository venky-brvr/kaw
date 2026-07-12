"""Async resource management."""

import asyncio
import threading
import warnings
import weakref
from typing import Protocol

import structlog

logger = structlog.get_logger()


class AsyncRunnable(Protocol):
    """An async runnable that supports 'run' and 'close'."""

    async def run(self) -> None:
        """Run the runnable."""

    def close(self) -> None:
        """Terminate the runnable."""


class AsyncDaemonManager:
    """Manage the lifecycle of an async daemon in its own thread."""

    def __init__(self, runnable: AsyncRunnable) -> None:
        self.runnable = runnable
        self._finalizer = weakref.finalize(self, self.close_resources)
        self._thread: threading.Thread | None = None
        self._event_loop: asyncio.AbstractEventLoop | None = None
        self._task: asyncio.Task | None = None

    def start(self) -> None:
        """Start the runnable on a new thread."""
        if self._thread:
            warnings.warn("A daemon has already been started", stacklevel=1)
            return

        t = threading.Thread(target=self.run_in_loop, daemon=True)
        self._thread = t
        self._thread.start()

    def run_in_loop(self) -> None:
        """Execute the runnable in its own event loop."""
        if not self._event_loop:
            self._event_loop = asyncio.new_event_loop()
            asyncio.set_event_loop(self._event_loop)

        task = self._event_loop.create_task(self.runnable.run())

        try:
            self._event_loop.run_until_complete(task)
        except asyncio.CancelledError:
            logger.info("Async runnable cancelled.")
        except Exception:
            logger.exception("Unknown error while trying to execute task")

    def close_resources(self) -> None:
        """Close resources."""
        if not self._event_loop:
            return

        # Kill the tasks first. If we call `close()` on the daemon
        # first we might run into race conditions if the daemon
        # is actively awaiting something and our call to `close()`
        # removes some neccessary resource (like a socket).
        if self._task:
            self._event_loop.call_soon_threadsafe(self._task.cancel)

        # Tell the daemon to cleanup.
        self.runnable.close()

        if self._thread and self._thread.is_alive():
            self._thread.join()

        # Then cleanup the event loop and resources.
        if self._event_loop and not self._event_loop.is_closed():
            self._event_loop.close()

        # GC me!
        self._event_loop = None
        self._thread = None
        self._task = None
