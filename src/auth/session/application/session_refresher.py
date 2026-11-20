from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.clock import Clock
from src.shared.domain.exceptions.domain_error import DomainValidationError, NotFoundError
from src.shared.domain.value_objects.datetime_utc import DatetimeUtc


class SessionRefresher:
    def __init__(
        self, session_repository: SessionRepository, clock: Clock, refresh_token_issuer: RefreshTokenIssuer
    ) -> None:
        self._repository = session_repository
        self._clock = clock
        self._issuer = refresh_token_issuer

    async def execute(self, refresh_token: str) -> Session:
        hashed_refresh_token = self._issuer.hash(refresh_token)
        existing_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        session = existing_session.unwrap_or_raise(SessionNotFound)
        if session.is_expired(at=DatetimeUtc(self._clock.now())):
            raise SessionExpired()


class SessionNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__(message="Session to refresh not found")


class SessionExpired(DomainValidationError):
    def __init__(self) -> None:
        super().__init__(message="The session has expired")
