import pytest
from expects import be_none, equal, expect
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.infra.persistence.postgres_session_repository import PostgresSessionRepository
from src.shared.domain.value_objects.optional import Optional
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
        saved_session = await self._repository.search(session.refresh_token)

        expect(saved_session).to_not(be_none)
        expect(session).to(equal(Optional.unwrap(saved_session)))

    async def test_should_return_empty_when_session_is_not_stored(self) -> None:
        saved_session = await self._repository.search(SessionRefreshToken("any-refresh-token"))

        expect(saved_session).to(equal(Optional.empty()))
