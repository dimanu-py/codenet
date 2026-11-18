import pytest
from expects import be_none, equal, expect
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_id import SessionId
from src.auth.session.infra.persistence.postgres_session_repository import PostgresSessionRepository
from src.auth.session.infra.persistence.session_model import SessionModel
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother


@pytest.mark.integration
@pytest.mark.asyncio
class TestPostgresSessionRepository:
    @pytest.fixture(autouse=True)
    def setup_method(self, session: AsyncSession) -> None:
        self._session = session
        self._repository = PostgresSessionRepository(session)

    async def test_should_save_and_find_stored_session(self) -> None:
        session = Session(**SessionPrimitivesMother.dummy())

        await self._repository.save(session)
        saved_session = await self._get_saved_account(session.id)

        expect(saved_session).to_not(be_none)
        expect(session).to(equal(saved_session))

    async def _get_saved_account(self, account_id: SessionId) -> Session | None:
        session = await self._session.get(SessionModel, account_id.value)
        return session.to_domain() if session else None
