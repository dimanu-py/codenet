import pytest
from expects import be_true, equal, expect

from src.auth.session.application.session_revoker import SessionRevoker
from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.persistence.in_memory_session_repository import InMemorySessionRepository
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.infra.mock_clock import MockClock


@pytest.mark.unit
class TestSessionRevoker:
    def setup_method(self) -> None:
        self._repository = InMemorySessionRepository()
        self._refresh_token_issuer = FakeRefreshTokenIssuer("any-refresh-token")
        self._clock = MockClock()
        self._revoker = SessionRevoker(
            repository=self._repository, refresh_token_issuer=self._refresh_token_issuer, clock=self._clock
        )

    async def test_should_revoke_active_session(self) -> None:
        active_session = SessionPrimitivesMother.active()
        await self._given_a_session_exists(active_session)
        revoked_at = DatetimeUtcPrimitivesMother.dummy()
        self._clock.should_generate(revoked_at)

        await self._revoker.execute(refresh_token=active_session["refresh_token"])

        hashed_refresh_token = self._refresh_token_issuer.hash(active_session["refresh_token"])
        stored_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        expect(stored_session.unwrap()).to(
            equal(
                Session(
                    id=active_session["id"],
                    account_id=active_session["account_id"],
                    refresh_token=hashed_refresh_token,
                    expires_at=active_session["expires_at"],
                    created_at=active_session["created_at"],
                    revoked_at=revoked_at,
                    previous_session_id=active_session["previous_session_id"],
                )
            )
        )

    async def test_should_ignore_session_that_was_never_issued(self) -> None:
        unknown_refresh_token = "unknown-refresh-token"

        await self._revoker.execute(refresh_token=unknown_refresh_token)

        hashed_refresh_token = self._refresh_token_issuer.hash(unknown_refresh_token)
        stored_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        expect(stored_session.is_empty()).to(be_true)

    async def test_should_ignore_session_that_is_revoked(self) -> None:
        revoked_session = SessionPrimitivesMother.revoked()
        await self._given_a_session_exists(revoked_session)

        await self._revoker.execute(refresh_token=revoked_session["refresh_token"])

        hashed_refresh_token = self._refresh_token_issuer.hash(revoked_session["refresh_token"])
        stored_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        expect(stored_session.unwrap()).to(
            equal(
                Session(
                    id=revoked_session["id"],
                    account_id=revoked_session["account_id"],
                    refresh_token=hashed_refresh_token,
                    expires_at=revoked_session["expires_at"],
                    created_at=revoked_session["created_at"],
                    revoked_at=revoked_session["revoked_at"],
                    previous_session_id=revoked_session["previous_session_id"],
                )
            )
        )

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
