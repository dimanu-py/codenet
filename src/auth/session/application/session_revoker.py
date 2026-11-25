from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.clock import Clock


class SessionRevoker:
    def __init__(self, repository: SessionRepository, refresh_token_issuer: RefreshTokenIssuer, clock: Clock) -> None:
        self._repository = repository
        self._refresh_token_issuer = refresh_token_issuer
        self._clock = clock

    async def execute(self, refresh_token: str) -> None:
        hashed_refresh_token = self._refresh_token_issuer.hash(refresh_token)
        stored_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        if stored_session.is_empty() or stored_session.unwrap().is_revoked():
            return
        stored_session.unwrap().revoke(at=self._clock.now())
        await self._repository.update(stored_session.unwrap())
