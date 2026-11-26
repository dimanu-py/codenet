import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.session.domain.session_repository import SessionRepository
from src.auth.session.infra.persistence.postgres_session_repository import PostgresSessionRepository
from tests.auth.session.infra.persistence.session_repository_contract import SessionRepositoryContract


@pytest.mark.integration
class TestPostgresSessionRepository(SessionRepositoryContract):
    @pytest.fixture
    def repository(self, session: AsyncSession) -> SessionRepository:
        return PostgresSessionRepository(session)
