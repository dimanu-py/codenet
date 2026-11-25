import pytest

from src.auth.session.application.session_revoker import SessionRevoker
from tests.auth.session.infra.mock_session_repository import MockSessionRepository


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionRevoker:
    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._revoker = SessionRevoker(repository=self._repository)

    async def test_should_ignore_session_that_was_never_issued(self) -> None:
        self._should_not_find_issued_session()

        await self._revoker.execute(refresh_token="unknown-refresh-token")

        self._repository.should_have_searched("unknown-refresh-token")

    def _should_not_find_issued_session(self) -> None:
        self._repository.should_not_find_session()
