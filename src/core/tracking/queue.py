"""
Event queue for async interaction capture.

Provides non-blocking event queue for AI interaction capture
to minimize latency impact on IDE.
"""

from collections import deque
from threading import Lock
from typing import Any


class EventQueue:
    """
    Thread-safe FIFO queue for capture events.

    Enables async processing of AI interactions with <10ms capture latency.
    """

    def __init__(self, max_size: int = 1000) -> None:
        """
        Initialize event queue.

        Args:
            max_size: Maximum number of events to hold in memory
        """
        self._queue: deque[dict[str, Any]] = deque(maxlen=max_size)
        self._lock = Lock()

    def enqueue(self, event: dict[str, Any]) -> None:
        """
        Add event to queue.

        Args:
            event: Event data to enqueue
        """
        with self._lock:
            self._queue.append(event)

    def dequeue(self) -> dict[str, Any] | None:
        """
        Remove and return next event from queue.

        Returns:
            Event data or None if queue is empty
        """
        with self._lock:
            if len(self._queue) > 0:
                return self._queue.popleft()
            return None

    def size(self) -> int:
        """
        Get current queue size.

        Returns:
            Number of events in queue
        """
        with self._lock:
            return len(self._queue)

    def clear(self) -> None:
        """Clear all events from queue."""
        with self._lock:
            self._queue.clear()

    def peek(self) -> dict[str, Any] | None:
        """
        View next event without removing it.

        Returns:
            Event data or None if queue is empty
        """
        with self._lock:
            if len(self._queue) > 0:
                return self._queue[0]
            return None

    def is_empty(self) -> bool:
        """
        Check if queue is empty.

        Returns:
            True if queue has no events
        """
        with self._lock:
            return len(self._queue) == 0
