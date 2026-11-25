from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository


class SessionRevoker:
    def __init__(self, repository: SessionRepository, refresh_token_issuer: RefreshTokenIssuer) -> None:
        self._repository = repository
        self._refresh_token_issuer = refresh_token_issuer

    async def execute(self, refresh_token: str) -> None:
        hashed_refresh_token = self._refresh_token_issuer.hash(refresh_token)
        session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        if session.is_empty() or session.unwrap().is_revoked():
            return
