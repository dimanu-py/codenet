import pytest

from src.auth.session.application.session_refresher import SessionExpired, SessionNotFound, SessionRefresher
from src.auth.session.domain.session import SessionPrimitives
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.mock_session_repository import MockSessionRepository
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.mock_clock import MockClock


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionRefresher:
    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._clock = MockClock()
        self._issuer = FakeRefreshTokenIssuer(raw_token="any-token")
        self._refresher = SessionRefresher(
            session_repository=self._repository,
            clock=self._clock,
            refresh_token_issuer=self._issuer,
        )

    async def test_should_hash_incoming_refresh_token_to_search(self) -> None:
        previous_session = SessionPrimitivesMother.dummy()
        self._should_find_session(previous_session)
        self._clock.should_generate(previous_session["expires_at"])
        incoming_refresh_token = "an-incoming-refresh-token"

        await self._refresher.execute(refresh_token=incoming_refresh_token)

        hashed_incoming_refresh_token = self._issuer.hash(incoming_refresh_token)
        self._should_have_searched_with_hashed_refresh_token(hashed_incoming_refresh_token)

    async def test_should_reject_expired_token(self) -> None:
        expired_session = SessionPrimitivesMother.expired()
        self._should_find_session(expired_session)
        self._clock.should_generate(DatetimeUtcPrimitivesMother.now())

        await async_expect(lambda: self._refresher.execute(refresh_token=expired_session["refresh_token"])).to(
            raise_error(SessionExpired)
        )

    async def test_should_reject_token_that_was_never_issued(self) -> None:
        self._should_not_find_issued_session()

        await async_expect(lambda: self._refresher.execute(refresh_token="unknown-refresh-token")).to(
            raise_error(SessionNotFound)
        )

    def _should_not_find_issued_session(self) -> None:
        self._repository.should_not_find_session()

    def _should_find_session(self, session: SessionPrimitives) -> None:
        self._repository.should_search_and_find(session)

    def _should_have_searched_with_hashed_refresh_token(self, refresh_token: str):
        self._repository.should_have_searched(refresh_token)
