"""In-memory FIFO management for simulation actions."""

from collections import deque
from datetime import datetime, timezone
from threading import RLock
from uuid import UUID, uuid4

from backend.schemas.action import (
    ActionCreateRequest,
    ActionQueueResponse,
    ActionResponse,
    ActionStatus,
    ActionType,
)


class ActionQueueFullError(LookupError):
    """Raised when a session action queue has reached its capacity."""

    def __init__(self, session_id: UUID, capacity: int) -> None:
        super().__init__(
            f"Action queue for session {session_id} is full "
            f"(capacity: {capacity})."
        )
        self.session_id = session_id
        self.capacity = capacity


class ActionManager:
    """Accept and store actions in independent per-session FIFO queues."""

    def __init__(self, capacity: int = 256) -> None:
        """Initialize the manager with a positive queue capacity."""
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError("capacity must be a positive integer")

        self.capacity = capacity
        self._queues: dict[UUID, deque[ActionResponse]] = {}
        self._lock = RLock()

    def enqueue_action(
        self,
        session_id: UUID,
        request: ActionCreateRequest,
    ) -> ActionResponse:
        """Create and append an accepted action to a session queue."""
        with self._lock:
            queue = self._get_or_create_queue(session_id)
            if len(queue) >= self.capacity:
                raise ActionQueueFullError(session_id, self.capacity)

            action = ActionResponse(
                request_id=uuid4(),
                session_id=session_id,
                action_type=request.action_type,
                vector=request.vector.model_copy(deep=True)
                if request.vector is not None
                else None,
                accepted_at=datetime.now(timezone.utc),
                status=ActionStatus.ACCEPTED,
            )
            queue.append(action)
            return action.model_copy(deep=True)

    def list_pending_actions(self, session_id: UUID) -> ActionQueueResponse:
        """Return a snapshot of pending actions without removing any."""
        with self._lock:
            queue = self._queues.get(session_id)
            if queue is None:
                return ActionQueueResponse(
                    session_id=session_id,
                    actions=[],
                    pending_count=0,
                    capacity=self.capacity,
                )
            actions = [
                action.model_copy(deep=True)
                for action in queue
            ]
            return ActionQueueResponse(
                session_id=session_id,
                actions=actions,
                pending_count=len(actions),
                capacity=self.capacity,
            )

    def dequeue_action(self, session_id: UUID) -> ActionResponse | None:
        """Remove and return the oldest pending action, if any."""
        with self._lock:
            queue = self._queues.get(session_id)
            if queue is None or not queue:
                return None
            return queue.popleft().model_copy(deep=True)

    def drain_actions(self, session_id: UUID) -> list[ActionResponse]:
        """Remove and return all pending actions in FIFO order."""
        with self._lock:
            queue = self._queues.get(session_id)
            if queue is None:
                return []
            actions = [
                action.model_copy(deep=True)
                for action in queue
            ]
            queue.clear()
            return actions

    def remove_session_queue(self, session_id: UUID) -> None:
        """Remove the queue associated with a session."""
        with self._lock:
            self._queues.pop(session_id, None)

    def get_pending_count(self, session_id: UUID) -> int:
        """Return the number of pending actions for a session."""
        with self._lock:
            queue = self._queues.get(session_id)
            return len(queue) if queue is not None else 0

    def _get_or_create_queue(
        self,
        session_id: UUID,
    ) -> deque[ActionResponse]:
        """Return or initialize a session queue while the lock is held."""
        queue = self._queues.get(session_id)
        if queue is None:
            queue = deque()
            self._queues[session_id] = queue
        return queue
