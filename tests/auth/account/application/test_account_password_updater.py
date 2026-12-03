import pytest
from expects import equal, expect

from src.auth.account.application.account_password_updater import (
    AccountNotFound,
    AccountPasswordUpdater,
    IncorrectPassword,
    NewPasswordMatchesCurrent,
)
from src.auth.account.domain.account import Account
from src.auth.account.domain.account_id import AccountId
from tests.auth.account.domain.mothers.account_primitives_mother import AccountPrimitivesMother
from tests.auth.account.infra.persistence.in_memory_account_repository import InMemoryAccountRepository
from tests.auth.shared.infra.fake_password_manager import FakePasswordManager
from tests.shared.expects.matchers import async_expect, raise_error


@pytest.mark.unit
class TestAccountPasswordUpdater:
    def setup_method(self) -> None:
        self._repository = InMemoryAccountRepository()
        self._password_manager = FakePasswordManager()
        self._updater = AccountPasswordUpdater(repository=self._repository, password_manager=self._password_manager)

    async def test_should_update_account_password(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()
        await self._repository.save(Account(**account_primitives))
        new_password = "new_password.super_secure"

        await self._updater.execute(
            account_id=account_primitives["id"],
            current_password=account_primitives["password"],
            new_password=new_password,
        )

        stored_account = await self._repository.search(AccountId(account_primitives["id"]))
        account_primitives.update({"password": self._password_manager.hash(new_password)})
        expect(stored_account.unwrap()).to(equal(Account(**account_primitives)))

    async def test_should_reject_change_password_when_account_is_not_found(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()

        await async_expect(
            lambda: self._updater.execute(
                account_id=account_primitives["id"],
                current_password=account_primitives["password"],
                new_password="new_password.super_secure",
            )
        ).to(raise_error(AccountNotFound))

    async def test_should_reject_change_password_when_new_password_matches_current(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()
        await self._repository.save(Account(**account_primitives))

        await async_expect(
            lambda: self._updater.execute(
                account_id=account_primitives["id"],
                current_password=account_primitives["password"],
                new_password=account_primitives["password"],
            )
        ).to(raise_error(NewPasswordMatchesCurrent))

    async def test_should_reject_change_password_when_current_password_is_incorrect(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()
        await self._repository.save(Account(**account_primitives))

        await async_expect(
            lambda: self._updater.execute(
                account_id=account_primitives["id"],
                current_password="incorrect.password",
                new_password="new_password.super_secure",
            )
        ).to(raise_error(IncorrectPassword))
