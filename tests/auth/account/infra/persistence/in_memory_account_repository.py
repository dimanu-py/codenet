from typing import override

from src.auth.account.application.account_signup import AccountEmailAlreadyExists, AccountUsernameAlreadyExists
from src.auth.account.domain.account import Account
from src.auth.account.domain.account_email import AccountEmail
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.account.domain.account_username import AccountUsername
from src.auth.account.domain.accounts import Accounts
from src.shared.domain.criteria.criteria import AndCriteria, Criteria, OrCriteria
from src.shared.domain.criteria.filter import Filter
from src.shared.domain.criteria.operator import Operator


class InMemoryAccountRepository(AccountRepository):
    def __init__(self) -> None:
        self._accounts: list[Account] = []

    @override
    async def save(self, account: Account) -> None:
        self._ensure_email_is_unique(account)
        self._ensure_username_is_unique(account)
        self._accounts.append(account)

    @override
    async def matching(self, criteria: Criteria) -> Accounts:
        return Accounts([account for account in self._accounts if self._satisfies(account, criteria)])

    def _ensure_email_is_unique(self, account: Account) -> None:
        email = AccountEmail(account.to_primitives()["email"])
        if any(stored.has_email(email) for stored in self._accounts):
            raise AccountEmailAlreadyExists()

    def _ensure_username_is_unique(self, account: Account) -> None:
        username = AccountUsername(account.to_primitives()["username"])
        if any(stored.has_username(username) for stored in self._accounts):
            raise AccountUsernameAlreadyExists()

    def _satisfies(self, account: Account, criteria: Criteria) -> bool:
        if isinstance(criteria, AndCriteria):
            return self._satisfies(account, criteria.left) and self._satisfies(account, criteria.right)
        if isinstance(criteria, OrCriteria):
            return self._satisfies(account, criteria.left) or self._satisfies(account, criteria.right)
        return all(self._satisfies_filter(account, filter_) for filter_ in criteria.filters)

    def _satisfies_filter(self, account: Account, filter_: Filter) -> bool:
        actual = str(account.to_primitives()[filter_.field_name()])
        expected = filter_.value.value
        if filter_.operator == Operator.EQUALS:
            return actual == expected
        if filter_.operator == Operator.NOT_EQUALS:
            return actual != expected
        if filter_.operator == Operator.CONTAINS:
            return expected in actual
        if filter_.operator == Operator.NOT_CONTAINS:
            return expected not in actual
        raise NotImplementedError(f"Unsupported operator: {filter_.operator}")
