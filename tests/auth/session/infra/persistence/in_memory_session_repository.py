from src.auth.session.domain.session import Session
from src.auth.session.domain.session_id import SessionId
from src.auth.session.domain.session_not_found import SessionNotFound
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.shared.domain.value_objects.optional import Optional


class InMemorySessionRepository(SessionRepository):
    def __init__(self) -> None:
        self._sessions_by_id: dict[SessionId, Session] = {}
        self._sessions_by_token: dict[SessionRefreshToken, Session] = {}

    async def save(self, session: Session) -> None:
        self._sessions_by_id[session.id] = session
        self._sessions_by_token[session.refresh_token] = session

    async def update(self, session: Session) -> None:
        if self._sessions_by_token.get(session.refresh_token) is None:
            raise SessionNotFound()
        self._sessions_by_id.update({session.id: session})
        self._sessions_by_token.update({session.refresh_token: session})

    async def search(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        return Optional.from_nullable(self._sessions_by_token.get(refresh_token))
