from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository


class SessionRevoker:
    def __init__(self, repository: SessionRepository) -> None:
        self._repository = repository

    async def execute(self, refresh_token: str) -> None:
        session = await self._repository.search(SessionRefreshToken(refresh_token))
        if session.is_empty():
            return
