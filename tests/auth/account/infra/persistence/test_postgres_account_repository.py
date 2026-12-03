import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.account.domain.account_repository import AccountRepository
from src.auth.account.infra.persistence.postgres_account_repository import PostgresAccountRepository
from tests.auth.account.infra.persistence.account_repository_contract import AccountRepositoryContract


@pytest.mark.integration
class TestPostgresAccountRepository(AccountRepositoryContract):
    @pytest.fixture
    def repository(self, session: AsyncSession) -> AccountRepository:
        return PostgresAccountRepository(session)
