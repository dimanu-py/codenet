from abc import ABC, abstractmethod

from src.auth.account.domain.account import Account
from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.accounts import Accounts
from src.shared.domain.criteria.criteria import Criteria
from src.shared.domain.value_objects.optional import Optional


class AccountRepository(ABC):
    @abstractmethod
    async def save(self, account: Account) -> None:
        raise NotImplementedError

    @abstractmethod
    async def matching(self, criteria: Criteria) -> Accounts:
        raise NotImplementedError

    @abstractmethod
    async def search(self, account_id: AccountId) -> Optional[Account]:
        raise NotImplementedError

    @abstractmethod
    async def update(self, account: Account) -> None:
        raise NotImplementedError
