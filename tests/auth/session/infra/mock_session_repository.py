from typing import override
from unittest.mock import AsyncMock

from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.value_objects.optional import Optional


class MockSessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._mock_save = AsyncMock()
        self._mock_find = AsyncMock()

    @override
    async def save(self, session: Session) -> None:
        await self._mock_save(session)

    @override
    async def search(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        return await self._mock_find(refresh_token)

    def should_have_saved(self, session: SessionPrimitives) -> None:
        self._mock_save.assert_awaited_once_with(Session(**session))

    def should_not_find_refresh_token(self) -> None:
        self._mock_find.return_value = Optional.empty()
