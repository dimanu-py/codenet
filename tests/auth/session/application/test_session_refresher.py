from datetime import timedelta

import pytest

from src.auth.session.application.session_refresher import SessionExpired, SessionNotFound, SessionRefresher
from src.auth.session.domain.session import SessionPrimitives
from tests.auth.session.domain.mothers.session_id_primitives_mother import SessionIdPrimitivesMother
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.mock_session_repository import MockSessionRepository
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.mock_clock import MockClock
from tests.shared.infra.mock_uuid_generator import MockUuidGenerator


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionRefresher:
    _SESSION_EXPIRATION_TTL_DAYS = 30

    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._clock = MockClock()
        self._issuer = FakeRefreshTokenIssuer(raw_token="any-token")
        self._id_generator = MockUuidGenerator()
        self._refresher = SessionRefresher(
            session_repository=self._repository,
            clock=self._clock,
            refresh_token_issuer=self._issuer,
            id_generator=self._id_generator,
        )

    async def test_should_hash_incoming_refresh_token_to_search(self) -> None:
        previous_session = SessionPrimitivesMother.dummy()
        self._should_find_session(previous_session)
        self._clock.should_generate(previous_session["expires_at"])
        self._id_generator.should_generate(SessionIdPrimitivesMother.any())
        incoming_refresh_token = "an-incoming-refresh-token"

        await self._refresher.execute(refresh_token=incoming_refresh_token)

        hashed_incoming_refresh_token = self._issuer.hash(incoming_refresh_token)
        self._should_have_searched_with_hashed_refresh_token(hashed_incoming_refresh_token)

    async def test_should_generate_a_refreshed_session(self) -> None:
        previous_session = SessionPrimitivesMother.dummy()
        self._should_find_session(previous_session)
        self._clock.should_generate(previous_session["expires_at"])
        new_session_id = SessionIdPrimitivesMother.any()
        self._id_generator.should_generate(new_session_id)

        refreshed_token = await self._refresher.execute(refresh_token="an-incoming-refresh-token")

        session = SessionPrimitives(
            id=new_session_id,
            account_id=previous_session["account_id"],
            refresh_token=self._issuer.hash(refreshed_token["refresh_token"]),
            created_at=DatetimeUtcPrimitivesMother.dummy(),
            expires_at=DatetimeUtcPrimitivesMother.dummy() + timedelta(days=self._SESSION_EXPIRATION_TTL_DAYS),
        )
        self._should_have_saved_session(session)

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

    def _should_have_saved_session(self, session: SessionPrimitives) -> None:
        self._repository.should_have_saved(session)
