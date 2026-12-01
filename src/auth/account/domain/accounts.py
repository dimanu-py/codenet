from value_object import List

from src.auth.account.domain.account import Account
from src.auth.account.domain.account_email import AccountEmail
from src.auth.account.domain.account_username import AccountUsername


class Accounts(List[Account]):
    def __init__(self, accounts: list[Account]) -> None:
        super().__init__(accounts)

    def has_accounts(self) -> bool:
        return len(self._value) > 0

    def has_email(self, email: str) -> bool:
        return any(account.has_email(AccountEmail(email)) for account in self._value)

    def has_username(self, username: str) -> bool:
        return any(account.has_username(AccountUsername(username)) for account in self._value)

    def first(self) -> Account:
        return self._value[0]
