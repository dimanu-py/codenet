from typing import override

from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_repository import SessionRepository


class PostgresSessionRepository(SessionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def save(self, session: Session) -> None:
        raise NotImplementedError
