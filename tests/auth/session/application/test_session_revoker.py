import pytest

from src.auth.session.application.session_revoker import SessionRevoker
from src.auth.session.domain.session import SessionPrimitives
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.mock_session_repository import MockSessionRepository


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionRevoker:
    def setup_method(self) -> None:
        self._repository = MockSessionRepository()
        self._refresh_token_issuer = FakeRefreshTokenIssuer("any-refresh-token")
        self._revoker = SessionRevoker(repository=self._repository, refresh_token_issuer=self._refresh_token_issuer)

    async def test_should_ignore_session_that_was_never_issued(self) -> None:
        self._should_not_find_issued_session()
        unknown_refresh_token = "unknown-refresh-token"

        await self._revoker.execute(refresh_token=unknown_refresh_token)

        hashed_refresh_token = self._refresh_token_issuer.hash(unknown_refresh_token)
        self._repository.should_have_searched(hashed_refresh_token)

    async def test_should_ignore_session_thas_is_revoked(self) -> None:
        revoked_session = SessionPrimitivesMother.revoked()
        self._should_find_session(revoked_session)

        await self._revoker.execute(refresh_token=revoked_session["refresh_token"])

        hashed_refresh_token = self._refresh_token_issuer.hash(revoked_session["refresh_token"])
        self._repository.should_have_searched(hashed_refresh_token)

    def _should_not_find_issued_session(self) -> None:
        self._repository.should_not_find_session()

    def _should_find_session(self, session: SessionPrimitives) -> None:
        self._repository.should_search_and_find(session)
