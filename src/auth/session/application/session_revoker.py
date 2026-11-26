from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.clock import Clock
from src.shared.domain.value_objects.optional import Optional


class SessionRevoker:
    def __init__(self, repository: SessionRepository, refresh_token_issuer: RefreshTokenIssuer, clock: Clock) -> None:
        self._repository = repository
        self._refresh_token_issuer = refresh_token_issuer
        self._clock = clock

    async def execute(self, refresh_token: str) -> None:
        session = await self._search_existing_session(refresh_token)
        if session.is_empty():
            return
        found_session = session.unwrap()
        if found_session.is_revoked():
            return
        await self._revoke_session(found_session)

    async def _revoke_session(self, session: Session) -> None:
        session.revoke(at=self._clock.now())
        await self._repository.update(session)

    async def _search_existing_session(self, refresh_token: str) -> Optional[Session]:
        hashed_refresh_token = self._refresh_token_issuer.hash(refresh_token)
        return await self._repository.search(SessionRefreshToken(hashed_refresh_token))
