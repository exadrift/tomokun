
"""
Tomokun Backend - Session Manager

This module manages conversation sessions and their lifecycle. Each session
represents a unique WebRTC connection for an AI conversation.

Key Features:
    - Session creation with unique IDs
    - State management (created, active, closing, closed)
    - Worker attachment and pipeline coordination
    - Graceful shutdown with cleanup

The SessionManager is instantiated as a global singleton (session_manager)
for use throughout the application.
"""

import asyncio
import logging
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone

from pipecat.pipeline.runner import WorkerRunner
from pipecat.pipeline.worker import PipelineWorker

from app.scenarios.registry import Scenario

logger = logging.getLogger(__name__)


@dataclass
class ManagedSession:
    """
    Represents a managed conversation session with its associated resources.
    
    Attributes:
        id: Unique session identifier
        scenario: The conversation scenario configuration
        created_at: Timestamp when the session was created
        status: Current session state (created, active, closing, closed)
        worker: Pipeline worker instance (if attached)
        runner: Worker runner instance (if attached)
        runner_task: asyncio Task for the runner (if running)
        cleanup_task: asyncio Task for cleanup operations
        lock: Asyncio lock for thread-safe operations
    """
    id: str
    scenario: Scenario
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    status: str = "created"
    worker: PipelineWorker | None = None
    runner: WorkerRunner | None = None
    runner_task: asyncio.Task | None = None
    cleanup_task: asyncio.Task | None = None
    lock: asyncio.Lock = field(default_factory=asyncio.Lock)


class SessionManager:
    """
    Manages conversation sessions and their lifecycle.
    
    Handles:
        - Creating new sessions with unique IDs
        - Storing and retrieving sessions by ID
        - Attaching pipeline workers to sessions
        - Graceful session termination with cleanup
    
    This class is thread-safe using async locks for concurrent access.
    """

    def __init__(self):
        """
        Initialize the session manager with an empty session store.
        
        The internal session dictionary stores ManagedSession objects
        keyed by their unique session ID.
        """
        self._sessions: dict[str, ManagedSession] = {}
        self._lock = asyncio.Lock()

    async def create(self, scenario: Scenario) -> ManagedSession:
        """
        Create a new conversation session.
        
        Args:
            scenario: The conversation scenario configuration to use
            
        Returns:
            ManagedSession: The newly created session object
        """
        session = ManagedSession(
            id=str(uuid.uuid4()),
            scenario=scenario,
        )

        async with self._lock:
            self._sessions[session.id] = session

        logger.info("Created session %s", session.id)
        return session

    async def get(self, session_id: str) -> ManagedSession | None:
        """
        Retrieve a session by its ID.
        
        Args:
            session_id: The unique session identifier
            
        Returns:
            ManagedSession if found, None otherwise
        """
        async with self._lock:
            return self._sessions.get(session_id)

    async def attach_worker(
        self,
        session_id: str,
        worker: PipelineWorker,
        runner: WorkerRunner,
        runner_task: asyncio.Task,
    ) -> bool:
        """
        Attach pipeline worker resources to a session.
        
        Marks the session as active if attachment is successful.
        
        Args:
            session_id: The session identifier
            worker: The PipelineWorker instance
            runner: The WorkerRunner instance
            runner_task: The asyncio Task for running the pipeline
            
        Returns:
            True if attachment succeeded, False if session is closing/closed
        """
        session = await self.get(session_id)

        if session is None:
            return False

        async with session.lock:
            if session.status in {"closing", "closed"}:
                return False

            if session.worker is not None:
                return False

            session.worker = worker
            session.runner = runner
            session.runner_task = runner_task
            session.status = "active"

        return True

    async def close(self, session_id: str) -> None:
        """
        Initiate graceful session closure.
        
        This method:
        1. Marks the session as "closing"
        2. Starts the cleanup task
        3. Waits for cleanup to complete
        
        Args:
            session_id: The session identifier to close
        """
        session = await self.get(session_id)

        if session is None:
            return

        async with session.lock:
            if session.status in {"closing", "closed"}:
                return

            session.status = "closing"

            if session.cleanup_task is None:
                session.cleanup_task = asyncio.create_task(
                    self._cleanup(session)
                )

            cleanup_task = session.cleanup_task

        await asyncio.shield(cleanup_task)

    async def _cleanup(self, session: ManagedSession) -> None:
        """
        Internal cleanup handler for session resources.
        
        Cancels the runner, waits for the runner task to complete,
        and removes the session from the session store.
        
        Args:
            session: The session to clean up
        """
        try:
            if session.runner is not None:
                await session.runner.cancel()

            if session.runner_task is not None:
                if session.runner_task is not asyncio.current_task():
                    try:
                        await asyncio.wait_for(
                            session.runner_task,
                            timeout=10,
                        )
                    except (asyncio.TimeoutError, asyncio.CancelledError):
                        if not session.runner_task.done():
                            session.runner_task.cancel()

            session.status = "closed"
            logger.info("Closed session %s", session.id)

        except Exception:
            logger.exception("Error cleaning up session %s", session.id)
            session.status = "closed"

        finally:
            async with self._lock:
                self._sessions.pop(session.id, None)


# Global singleton for session management
session_manager = SessionManager()
