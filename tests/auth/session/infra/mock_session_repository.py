from typing import override
from unittest.mock import AsyncMock

from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.value_objects.optional import Optional


class MockSessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._mock_save = AsyncMock()
        self._mock_update = AsyncMock()
        self._mock_search = AsyncMock()

    @override
    async def save(self, session: Session) -> None:
        await self._mock_save(session)

    @override
    async def update(self, session: Session) -> None:
        await self._mock_update(session)

    @override
    async def search(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        return await self._mock_search(refresh_token)

    def should_have_saved(self, session: SessionPrimitives) -> None:
        self._mock_save.assert_awaited_once_with(Session(**session))

    def should_have_updated(self, session: SessionPrimitives) -> None:
        self._mock_update.assert_awaited_once_with(Session(**session))

    def should_not_have_updated(self) -> None:
        self._mock_update.assert_not_awaited()

    def should_not_find_session(self) -> None:
        self._mock_search.return_value = Optional.empty()

    def should_search_and_find(self, session: SessionPrimitives) -> None:
        self._mock_search.return_value = Optional.of(Session(**session))

    def should_have_searched(self, refresh_token: str) -> None:
        self._mock_search.assert_awaited_once_with(SessionRefreshToken(refresh_token))
