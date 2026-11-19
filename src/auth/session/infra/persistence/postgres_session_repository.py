from typing import override

from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.infra.persistence.session_model import SessionModel
from src.shared.domain.value_objects.optional import Optional


class PostgresSessionRepository(SessionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def save(self, session: Session) -> None:
        session_to_save = SessionModel.from_domain(session)
        self._session.add(session_to_save)
        await self._session.flush()

    @override
    async def find(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        raise NotImplementedError
