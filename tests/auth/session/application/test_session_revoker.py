import pytest

from src.auth.session.application.session_revoker import SessionRevoker
from src.auth.session.domain.session import SessionPrimitives
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.mock_session_repository import MockSessionRepository
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.infra.mock_clock import MockClock


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionRevoker:
    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._refresh_token_issuer = FakeRefreshTokenIssuer("any-refresh-token")
        self._clock = MockClock()
        self._revoker = SessionRevoker(
            repository=self._repository, refresh_token_issuer=self._refresh_token_issuer, clock=self._clock
        )

    async def test_should_revoke_active_session(self) -> None:
        active_session = SessionPrimitivesMother.active()
        self._should_find_session(active_session)
        revoked_at = DatetimeUtcPrimitivesMother.dummy()
        self._clock.should_generate(revoked_at)

        await self._revoker.execute(refresh_token=active_session["refresh_token"])

        revoked_session = SessionPrimitives(
            id=active_session["id"],
            account_id=active_session["account_id"],
            refresh_token=active_session["refresh_token"],
            expires_at=active_session["expires_at"],
            created_at=active_session["created_at"],
            revoked_at=revoked_at,
            previous_session_id=active_session["previous_session_id"],
        )
        self._repository.should_have_updated(revoked_session)

    async def test_should_ignore_session_that_was_never_issued(self) -> None:
        self._should_not_find_issued_session()
        unknown_refresh_token = "unknown-refresh-token"

        await self._revoker.execute(refresh_token=unknown_refresh_token)

        hashed_refresh_token = self._refresh_token_issuer.hash(unknown_refresh_token)
        self._repository.should_have_searched(hashed_refresh_token)
        self._repository.should_not_have_updated()

    async def test_should_ignore_session_that_is_revoked(self) -> None:
        revoked_session = SessionPrimitivesMother.revoked()
        self._should_find_session(revoked_session)

        await self._revoker.execute(refresh_token=revoked_session["refresh_token"])

        hashed_refresh_token = self._refresh_token_issuer.hash(revoked_session["refresh_token"])
        self._repository.should_have_searched(hashed_refresh_token)
        self._repository.should_not_have_updated()

    def _should_not_find_issued_session(self) -> None:
        self._repository.should_not_find_session()

    def _should_find_session(self, session: SessionPrimitives) -> None:
        self._repository.should_search_and_find(session)
