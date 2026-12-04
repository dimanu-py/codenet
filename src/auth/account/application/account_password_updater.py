from src.auth.account.domain.account import Account
from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.shared.domain.password_manager import PasswordManager
from src.shared.domain.clock import Clock
from src.shared.domain.event_bus.event_bus import EventBus
from src.shared.domain.exceptions.domain_error import InvalidCredentials, NotFoundError


class AccountPasswordUpdater:
    def __init__(
        self, repository: AccountRepository, password_manager: PasswordManager, clock: Clock, event_bus: EventBus
    ) -> None:
        self._repository = repository
        self._password_manager = password_manager
        self._clock = clock
        self._event_bus = event_bus

    async def execute(self, account_id: str, current_password: str, new_password: str) -> None:
        account = await self._ensure_account_exists(account_id)
        self._ensure_introduced_password_matches_real_current_password(account, current_password)
        self._ensure_new_password_does_not_match_current_password(account, new_password)
        await self._change_password(account, new_password)

    async def _change_password(self, account: Account, new_password: str) -> None:
        account.change_password(password=self._password_manager.hash(new_password), changed_at=self._clock.now())
        await self._repository.update(account)
        await self._event_bus.publish(account.pull_domain_events())

    def _ensure_new_password_does_not_match_current_password(self, account: Account, new_password: str) -> None:
        if account.password_matches(password=new_password, password_manager=self._password_manager):
            raise NewPasswordMatchesCurrent()

    def _ensure_introduced_password_matches_real_current_password(
        self, account: Account, current_password: str
    ) -> None:
        if account.password_is_incorrect(password=current_password, password_manager=self._password_manager):
            raise IncorrectPassword()

    async def _ensure_account_exists(self, account_id: str) -> Account:
        account = await self._repository.search(AccountId(account_id))
        return account.unwrap_or_raise(lambda: AccountNotFound(account_id))


class NewPasswordMatchesCurrent(InvalidCredentials):
    def __init__(self) -> None:
        super().__init__(message="New password cannot be the same as previous")


class IncorrectPassword(InvalidCredentials):
    def __init__(self) -> None:
        super().__init__(message="Incorrect password")


class AccountNotFound(NotFoundError):
    def __init__(self, account_id: str) -> None:
        super().__init__(message=f"Account not found with id {account_id}")
