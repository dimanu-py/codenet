import pytest

from src.auth.account.domain.account_repository import AccountRepository
from tests.auth.account.infra.persistence.account_repository_contract import AccountRepositoryContract
from tests.auth.account.infra.persistence.in_memory_account_repository import InMemoryAccountRepository


@pytest.mark.integration
class TestInMemoryAccountRepository(AccountRepositoryContract):
    @pytest.fixture
    def repository(self) -> AccountRepository:
        return InMemoryAccountRepository()
