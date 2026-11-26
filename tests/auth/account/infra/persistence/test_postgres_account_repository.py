import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.account.domain.account import Account
from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.account.infra.persistence.account_model import AccountModel
from src.auth.account.infra.persistence.postgres_account_repository import PostgresAccountRepository
from tests.auth.account.infra.persistence.account_repository_contract import AccountRepositoryContract


@pytest.mark.integration
class TestPostgresAccountRepository(AccountRepositoryContract):
    @pytest.fixture
    def repository(self, session: AsyncSession) -> AccountRepository:
        self._session = session
        return PostgresAccountRepository(session)

    async def _get_saved_account(self, account_id: AccountId) -> Account | None:
        account = await self._session.get(AccountModel, account_id.value)
        return account.to_domain() if account else None
