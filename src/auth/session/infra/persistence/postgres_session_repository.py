from typing import override

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_not_found import SessionNotFound
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.domain.sessions import Sessions
from src.auth.session.infra.persistence.session_model import SessionModel
from src.shared.domain.criteria.criteria import Criteria
from src.shared.domain.value_objects.optional import Optional
from src.shared.infra.criteria.criteria_to_sqlalchemy_converter import CriteriaToSqlalchemyConverter


class PostgresSessionRepository(SessionRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def save(self, session: Session) -> None:
        session_to_save = SessionModel.from_domain(session)
        self._session.add(session_to_save)
        await self._session.flush()

    @override
    async def update(self, session: Session) -> None:
        stored_session = await self._session.get(SessionModel, session.id.value)
        if stored_session is None:
            raise SessionNotFound()
        stored_session.update_from_domain(session)
        await self._session.flush()

    @override
    async def search(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        query = await self._session.execute(
            select(SessionModel).where(SessionModel.refresh_token == refresh_token.value)
        )
        stored_refresh_token = query.scalar_one_or_none()
        return Optional.lift(stored_refresh_token, lambda model: model.to_domain())

    @override
    async def matching(self, criteria: Criteria) -> Sessions:
        converter = CriteriaToSqlalchemyConverter()
        query = converter.convert(model=SessionModel, criteria=criteria)
        stored_sessions = await self._session.scalars(query)
        return Sessions([session.to_domain() for session in stored_sessions])
