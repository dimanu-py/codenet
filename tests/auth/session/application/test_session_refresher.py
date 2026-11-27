from datetime import timedelta

import pytest
from expects import be_true, equal, expect
from expects.matchers.built_in import have_keys

from src.auth.session.application.session_refresher import (
    SessionAlreadyRotated,
    SessionExpired,
    SessionRefresher,
)
from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_not_found import SessionNotFound
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.shared.domain.value_objects.optional import Optional
from tests.auth.session.domain.mothers.session_id_primitives_mother import SessionIdPrimitivesMother
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_access_token_issuer import FakeAccessTokenIssuer
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.persistence.in_memory_session_repository import InMemorySessionRepository
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.mock_clock import MockClock
from tests.shared.infra.mock_uuid_generator import MockUuidGenerator


@pytest.mark.unit
class TestSessionRefresher:
    _SESSION_EXPIRATION_TTL_DAYS = 30
    _NEW_REFRESH_TOKEN = "new-refresh-token"
    _PREVIOUS_SESSION = SessionPrimitivesMother.active()
    _REFRESHED_SESSION_ID = SessionIdPrimitivesMother.any()
    _ANY_TIME = DatetimeUtcPrimitivesMother.dummy()
    _REFRESHED_ACCESS_TOKEN = {
        "access_token": "ee9c873b-3ec4-4ece-8fe7-4eb8734cacde",
        "token_type": "bearer",
        "expires_in": 3600,
    }

    def setup_method(self) -> None:
        self._repository = InMemorySessionRepository()
        self._clock = MockClock()
        self._refresh_token_issuer = FakeRefreshTokenIssuer(raw_token=self._NEW_REFRESH_TOKEN)
        self._id_generator = MockUuidGenerator()
        self._refresher = SessionRefresher(
            session_repository=self._repository,
            clock=self._clock,
            refresh_token_issuer=self._refresh_token_issuer,
            id_generator=self._id_generator,
            access_token_issuer=FakeAccessTokenIssuer(self._REFRESHED_ACCESS_TOKEN),
        )

    async def test_should_generate_a_new_refresh_token(self) -> None:
        await self._given_a_session_exists(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        session_token = await self._refresher.execute(refresh_token=self._PREVIOUS_SESSION["refresh_token"])

        expect(session_token).to(have_keys({"refresh_token": self._NEW_REFRESH_TOKEN}))

    async def test_should_issue_a_new_access_token(self) -> None:
        await self._given_a_session_exists(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        refreshed_token = await self._refresher.execute(refresh_token=self._PREVIOUS_SESSION["refresh_token"])

        expect(refreshed_token).to(have_keys(self._REFRESHED_ACCESS_TOKEN))

    async def test_should_generate_a_refreshed_session(self) -> None:
        await self._given_a_session_exists(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        session_token = await self._refresher.execute(refresh_token=self._PREVIOUS_SESSION["refresh_token"])

        hashed_refresh_token, stored_session = await self._get_stored_session(session_token["refresh_token"])
        expect(stored_session.unwrap()).to(
            equal(
                Session(
                    id=self._REFRESHED_SESSION_ID,
                    account_id=self._PREVIOUS_SESSION["account_id"],
                    refresh_token=hashed_refresh_token,
                    created_at=self._ANY_TIME,
                    expires_at=self._ANY_TIME + timedelta(days=self._SESSION_EXPIRATION_TTL_DAYS),
                    revoked_at=None,
                    previous_session_id=self._PREVIOUS_SESSION["id"],
                )
            )
        )

    async def _get_stored_session(self, refresh_token: str) -> tuple[str, Optional[Session]]:
        hashed_refresh_token = self._refresh_token_issuer.hash(refresh_token)
        stored_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        return hashed_refresh_token, stored_session

    async def test_should_revoke_previous_session(self) -> None:
        await self._given_a_session_exists(self._PREVIOUS_SESSION)
        self._should_get_current_time()
        self._should_generate_new_session_id()

        await self._refresher.execute(refresh_token=self._PREVIOUS_SESSION["refresh_token"])

        _, previous_session = await self._get_stored_session(self._PREVIOUS_SESSION["refresh_token"])
        expect(previous_session.unwrap().is_revoked()).to(be_true)

    async def test_should_reject_expired_session(self) -> None:
        expired_session = SessionPrimitivesMother.expired()
        await self._given_a_session_exists(expired_session)
        self._clock.should_generate(DatetimeUtcPrimitivesMother.future())

        await async_expect(lambda: self._refresher.execute(refresh_token=expired_session["refresh_token"])).to(
            raise_error(SessionExpired)
        )

    async def test_should_reject_session_that_was_never_issued(self) -> None:
        await async_expect(lambda: self._refresher.execute(refresh_token="unknown-refresh-token")).to(
            raise_error(SessionNotFound)
        )

    async def test_should_reject_a_revoked_session(self) -> None:
        already_refreshed_session = SessionPrimitivesMother.revoked()
        await self._given_a_session_exists(already_refreshed_session)
        self._should_get_current_time()

        await async_expect(
            lambda: self._refresher.execute(refresh_token=already_refreshed_session["refresh_token"])
        ).to(raise_error(SessionAlreadyRotated))

    async def _given_a_session_exists(self, session: SessionPrimitives) -> None:
        stored_session_primitives = SessionPrimitives(
            id=session["id"],
            account_id=session["account_id"],
            refresh_token=self._refresh_token_issuer.hash(session["refresh_token"]),
            expires_at=session["expires_at"],
            created_at=session["created_at"],
            revoked_at=session["revoked_at"],
            previous_session_id=session["previous_session_id"],
        )
        await self._repository.save(Session(**stored_session_primitives))

    def _should_get_current_time(self) -> None:
        self._clock.should_generate(self._ANY_TIME)

    def _should_generate_new_session_id(self) -> None:
        self._id_generator.should_generate(self._REFRESHED_SESSION_ID)
