import pytest

from src.auth.session.domain.session_repository import SessionRepository
from tests.auth.session.infra.persistence.in_memory_session_repository import InMemorySessionRepository
from tests.auth.session.infra.persistence.session_repository_contract import SessionRepositoryContract


@pytest.mark.integration
class TestInMemorySessionRepository(SessionRepositoryContract):
    @pytest.fixture
    def repository(self) -> SessionRepository:
        return InMemorySessionRepository()
