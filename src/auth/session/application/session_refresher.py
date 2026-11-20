from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.exceptions.domain_error import DomainValidationError, NotFoundError


class SessionRefresher:
    def __init__(self, session_repository: SessionRepository) -> None:
        self._repository = session_repository

    async def execute(self, refresh_token: str) -> dict:
        existing_refresh_token = await self._repository.search(SessionRefreshToken(refresh_token))
        existing_refresh_token.unwrap_or_raise(RefreshTokenNotFound)
    async def execute(self, refresh_token: str) -> Session:
        existing_session = await self._repository.search(SessionRefreshToken(refresh_token))
        session = existing_session.unwrap_or_raise(SessionNotFound)


class SessionNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__(message="Session to refresh not found")


class SessionExpired(DomainValidationError):
    def __init__(self) -> None:
        super().__init__(message="The session has expired")
