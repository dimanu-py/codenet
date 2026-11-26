import pytest

from src.auth.account.domain.account import Account
from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from tests.auth.account.infra.persistence.account_repository_contract import AccountRepositoryContract
from tests.auth.account.infra.persistence.in_memory_account_repository import InMemoryAccountRepository


@pytest.mark.integration
class TestInMemoryAccountRepository(AccountRepositoryContract):
    @pytest.fixture
    def repository(self) -> AccountRepository:
        self._repository = InMemoryAccountRepository()
        return self._repository

    async def _get_saved_account(self, account_id: AccountId) -> Account | None:
        return next(account for account in self._repository._accounts if account.id == account_id)
