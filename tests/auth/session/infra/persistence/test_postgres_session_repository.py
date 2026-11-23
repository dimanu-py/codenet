import pytest
from expects import be_none, equal, expect
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session import Session, SessionPrimitives
from src.auth.session.domain.session_not_found import SessionNotFound
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.infra.persistence.postgres_session_repository import PostgresSessionRepository
from src.shared.domain.value_objects.optional import Optional
from tests.auth.session.domain.mothers.session_primitives_mother import SessionPrimitivesMother
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.expects.matchers import async_expect, raise_error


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
        expect(session).to(equal(saved_session.unwrap()))

    async def test_should_return_empty_when_session_is_not_stored(self) -> None:
        saved_session = await self._repository.search(SessionRefreshToken("any-refresh-token"))

        expect(saved_session).to(equal(Optional.empty()))

    async def test_should_update_existing_session(self) -> None:
        existing_session_primitives = SessionPrimitivesMother.dummy()
        await self._repository.save(Session(**existing_session_primitives))
        updated_session_primitives = SessionPrimitives(
            id=existing_session_primitives["id"],
            created_at=existing_session_primitives["created_at"],
            refresh_token=existing_session_primitives["refresh_token"],
            account_id=existing_session_primitives["account_id"],
            expires_at=existing_session_primitives["expires_at"],
            revoked_at=DatetimeUtcPrimitivesMother.future(),
            previous_session_id=existing_session_primitives["previous_session_id"],
        )
        updated_session = Session(**updated_session_primitives)

        await self._repository.update(updated_session)
        stored_session = await self._repository.search(SessionRefreshToken(updated_session_primitives["refresh_token"]))

        expect(stored_session).to_not(be_none)
        expect(updated_session).to(equal(stored_session.unwrap()))

    async def test_should_not_allow_to_update_non_existing_session(self) -> None:
        updated_session = Session(**SessionPrimitivesMother.dummy())

        await async_expect(lambda: self._repository.update(updated_session)).to(raise_error(SessionNotFound))
