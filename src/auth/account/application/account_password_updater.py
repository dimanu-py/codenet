from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.shared.domain.password_manager import PasswordManager
from src.shared.domain.exceptions.domain_error import InvalidCredentials, NotFoundError


class AccountPasswordUpdater:
    def __init__(self, repository: AccountRepository, password_manager: PasswordManager) -> None:
        self._repository = repository
        self._password_manager = password_manager

    async def execute(self, account_id: str, current_password: str, new_password: str) -> None:
        account = await self._repository.search(AccountId(account_id))
        account = account.unwrap_or_raise(lambda: AccountNotFound(account_id))
        if account.password_is_incorrect(password=current_password, password_manager=self._password_manager):
            raise IncorrectPassword()
        if account.password_matches(password=new_password, password_manager=self._password_manager):
            raise NewPasswordMatchesCurrent()
        account.change_password(self._password_manager.hash(new_password))
        await self._repository.update(account)


class NewPasswordMatchesCurrent(InvalidCredentials):
    def __init__(self) -> None:
        super().__init__(message="New password cannot be the same as previous")


class IncorrectPassword(InvalidCredentials):
    def __init__(self) -> None:
        super().__init__(message="Incorrect password")


class AccountNotFound(NotFoundError):
    def __init__(self, account_id: str) -> None:
        super().__init__(message=f"Account not found with id {account_id}")
