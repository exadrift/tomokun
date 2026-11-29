
# app/services/session_manager.py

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
    def __init__(self):
        self._sessions: dict[str, ManagedSession] = {}
        self._lock = asyncio.Lock()

    async def create(self, scenario: Scenario) -> ManagedSession:
        session = ManagedSession(
            id=str(uuid.uuid4()),
            scenario=scenario,
        )

        async with self._lock:
            self._sessions[session.id] = session

        logger.info("Created session %s", session.id)
        return session

    async def get(self, session_id: str) -> ManagedSession | None:
        async with self._lock:
            return self._sessions.get(session_id)

    async def attach_worker(
        self,
        session_id: str,
        worker: PipelineWorker,
        runner: WorkerRunner,
        runner_task: asyncio.Task,
    ) -> bool:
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


session_manager = SessionManager()
