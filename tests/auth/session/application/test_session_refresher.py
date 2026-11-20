import pytest

from src.auth.session.application.session_refresher import RefreshTokenNotFound, SessionRefresher
from tests.auth.session.infra.mock_session_repository import MockSessionRepository
from tests.shared.expects.matchers import async_expect, raise_error


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionRefresher:
    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._refresher = SessionRefresher(session_repository=self._repository)

    async def test_should_reject_token_that_was_never_issued(self) -> None:
        self._should_not_find_issued_session()

        await async_expect(lambda: self._refresher.execute(refresh_token="unknown-refresh-token")).to(
            raise_error(SessionNotFound)
        )

    def _should_not_find_issued_session(self) -> None:
        self._repository.should_not_find_session()

    def _should_find_session(self, session: SessionPrimitives) -> None:
        self._repository.should_search_and_find(session)
