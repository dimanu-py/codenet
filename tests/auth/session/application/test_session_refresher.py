from datetime import timedelta

import pytest
from expects import expect
from expects.matchers.built_in import have_keys

from src.auth.session.application.session_refresher import (
    SessionAlreadyRotated,
    SessionExpired,
    SessionRefresher,
)
from src.auth.session.domain.session import SessionPrimitives
from src.auth.session.domain.session_not_found import SessionNotFound
from tests.auth.session.domain.mothers.session_id_primitives_mother import SessionIdPrimitivesMother
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_access_token_issuer import FakeAccessTokenIssuer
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
    _PREVIOUS_SESSION = SessionPrimitivesMother.active()
    _REFRESHED_SESSION_ID = SessionIdPrimitivesMother.any()
    _NOW = DatetimeUtcPrimitivesMother.dummy()
    _REFRESHED_ACCESS_TOKEN = {
        "access_token": "ee9c873b-3ec4-4ece-8fe7-4eb8734cacde",
        "token_type": "bearer",
        "expires_in": 3600,
    }

    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._clock = MockClock()
        self._refresh_token_issuer = FakeRefreshTokenIssuer(raw_token="any-token")
        self._id_generator = MockUuidGenerator()
        self._refresher = SessionRefresher(
            session_repository=self._repository,
            clock=self._clock,
            refresh_token_issuer=self._refresh_token_issuer,
            id_generator=self._id_generator,
            access_token_issuer=FakeAccessTokenIssuer(self._REFRESHED_ACCESS_TOKEN),
        )

    async def test_should_hash_incoming_refresh_token_to_search(self) -> None:
        self._should_find_session(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()
        incoming_refresh_token = "an-incoming-refresh-token"

        await self._refresher.execute(refresh_token=incoming_refresh_token)

        hashed_incoming_refresh_token = self._refresh_token_issuer.hash(incoming_refresh_token)
        self._should_have_searched_with_hashed_refresh_token(hashed_incoming_refresh_token)

    async def test_should_generate_a_refreshed_session(self) -> None:
        self._should_find_session(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        refreshed_token = await self._refresher.execute(refresh_token="an-incoming-refresh-token")

        session = SessionPrimitives(
            id=self._REFRESHED_SESSION_ID,
            account_id=self._PREVIOUS_SESSION["account_id"],
            refresh_token=self._refresh_token_issuer.hash(refreshed_token["refresh_token"]),
            created_at=self._NOW,
            expires_at=self._NOW + timedelta(days=self._SESSION_EXPIRATION_TTL_DAYS),
            revoked_at=None,
            previous_session_id=self._PREVIOUS_SESSION["id"],
        )
        self._should_have_saved_session(session)

    async def test_should_revoke_previous_session(self) -> None:
        self._should_find_session(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        await self._refresher.execute(refresh_token="an-incoming-refresh-token")

        revoked_session = SessionPrimitives(
            id=self._PREVIOUS_SESSION["id"],
            account_id=self._PREVIOUS_SESSION["account_id"],
            refresh_token=self._PREVIOUS_SESSION["refresh_token"],
            created_at=self._PREVIOUS_SESSION["created_at"],
            expires_at=self._PREVIOUS_SESSION["expires_at"],
            revoked_at=self._NOW,
            previous_session_id=None,
        )
        self._should_have_updated_session(revoked_session)

    async def test_should_issue_a_new_access_token(self) -> None:
        self._should_find_session(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        refreshed_token = await self._refresher.execute(refresh_token="an-incoming-refresh-token")

        expect(refreshed_token).to(have_keys(self._REFRESHED_ACCESS_TOKEN))

    async def test_should_reject_expired_session(self) -> None:
        expired_session = SessionPrimitivesMother.expired()
        self._should_find_session(expired_session)
        self._clock.should_generate(DatetimeUtcPrimitivesMother.future())

        await async_expect(lambda: self._refresher.execute(refresh_token=expired_session["refresh_token"])).to(
            raise_error(SessionExpired)
        )

    async def test_should_reject_session_that_was_never_issued(self) -> None:
        self._should_not_find_issued_session()

        await async_expect(lambda: self._refresher.execute(refresh_token="unknown-refresh-token")).to(
            raise_error(SessionNotFound)
        )

    async def test_should_reject_a_session_that_was_already_refreshed(self) -> None:
        already_refreshed_session = SessionPrimitivesMother.revoked()
        self._should_find_session(already_refreshed_session)
        self._should_get_current_time()

        await async_expect(
            lambda: self._refresher.execute(refresh_token=already_refreshed_session["refresh_token"])
        ).to(raise_error(SessionAlreadyRotated))

    def _should_not_find_issued_session(self) -> None:
        self._repository.should_not_find_session()

    def _should_find_session(self, session: SessionPrimitives) -> None:
        self._repository.should_search_and_find(session)

    def _should_have_searched_with_hashed_refresh_token(self, refresh_token: str):
        self._repository.should_have_searched(refresh_token)

    def _should_have_saved_session(self, session: SessionPrimitives) -> None:
        self._repository.should_have_saved(session)

    def _should_have_updated_session(self, session: SessionPrimitives) -> None:
        self._repository.should_have_updated(session)

    def _should_get_current_time(self) -> None:
        self._clock.should_generate(self._NOW)

    def _should_generate_new_session_id(self) -> None:
        self._id_generator.should_generate(self._REFRESHED_SESSION_ID)
