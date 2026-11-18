from typing import override
from unittest.mock import AsyncMock

from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_repository import SessionRepository


class MockSessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._mock_save = AsyncMock()

    @override
    async def save(self, session: Session) -> None:
        await self._mock_save(session)

    def should_have_saved(self, session: SessionPrimitives) -> None:
        self._mock_save.assert_awaited_once_with(Session(**session))
