from src.auth.session.application.session_authenticator import SessionToken
from src.auth.session.domain.access_token_issuer import AccessTokenIssuer
from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.clock import Clock
from src.shared.domain.exceptions.domain_error import DomainValidationError, NotFoundError
from src.shared.domain.uuid_generator import UuidGenerator


class SessionRefresher:
    def __init__(
        self,
        session_repository: SessionRepository,
        clock: Clock,
        refresh_token_issuer: RefreshTokenIssuer,
        id_generator: UuidGenerator,
        access_token_issuer: AccessTokenIssuer,
    ) -> None:
        self._repository = session_repository
        self._clock = clock
        self._issuer = refresh_token_issuer
        self._id_generator = id_generator
        self._access_token_issuer = access_token_issuer

    async def execute(self, refresh_token: str) -> SessionToken:
        previous_session = await self._ensure_previous_session_exists_and_is_active(refresh_token)
        await self._revoke_session(previous_session)
        new_refresh_token = self._issue_new_refresh_token()
        await self._refresh_and_store_new_session(new_refresh_token, previous_session)
        refreshed_access_token = self._issue_new_access_token(previous_session)
        return SessionToken(
            **refreshed_access_token,
            refresh_token=new_refresh_token,
        )

    def _issue_new_access_token(self, previous_session: Session) -> dict:
        return self._access_token_issuer.generate_token(previous_session.account_id.value)

    async def _refresh_and_store_new_session(self, new_refresh_token: str, previous_session: Session) -> None:
        refreshed_session = Session.refresh(
            previous_session=previous_session,
            session_id=self._id_generator.random(),
            refresh_token=self._issuer.hash(new_refresh_token),
            created_at=self._clock.now(),
        )
        await self._repository.save(refreshed_session)

    async def _revoke_session(self, session: Session) -> None:
        session.revoke(at=self._clock.now())
        await self._repository.update(session)

    def _issue_new_refresh_token(self) -> str:
        return self._issuer.generate()

    async def _ensure_previous_session_exists_and_is_active(self, incoming_refresh_token: str) -> Session:
        hashed_refresh_token = self._issuer.hash(incoming_refresh_token)
        previous_session = await self._repository.search(SessionRefreshToken(hashed_refresh_token))
        session = previous_session.unwrap_or_raise(SessionNotFound)
        if session.is_expired(at=self._clock.now()):
            raise SessionExpired()
        if session.is_revoked():
            raise SessionAlreadyRotated()
        return session


class SessionNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__(message="Session to refresh not found")


class SessionExpired(DomainValidationError):
    def __init__(self) -> None:
        super().__init__(message="The session has expired")


class SessionAlreadyRotated(DomainValidationError):
    def __init__(self) -> None:
        super().__init__(message="Session has already been rotated")
