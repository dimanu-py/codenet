from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.shared.domain.password_manager import PasswordManager


class AccountPasswordUpdater:
    def __init__(self, repository: AccountRepository, password_manager: PasswordManager) -> None:
        self._repository = repository
        self._password_manager = password_manager

    async def execute(self, account_id: str, current_password: str, new_password: str) -> None:
        account = await self._repository.search(AccountId(account_id))
        account = account.unwrap()
        account.change_password(self._password_manager.hash(new_password))
        await self._repository.update(account)
