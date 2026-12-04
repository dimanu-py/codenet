import pytest
from expects import equal, expect

from src.auth.account.application.account_password_updater import (
    AccountNotFound,
    AccountPasswordUpdater,
    IncorrectPassword,
    NewPasswordMatchesCurrent,
)
from src.auth.account.domain.account import Account, AccountPrimitives
from src.auth.account.domain.account_id import AccountId
from tests.auth.account.domain.mothers.account_password_changed_mother import AccountPasswordChangedMother
from tests.auth.account.domain.mothers.account_primitives_mother import AccountPrimitivesMother
from tests.auth.account.infra.persistence.in_memory_account_repository import InMemoryAccountRepository
from tests.auth.shared.infra.fake_password_manager import FakePasswordManager
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.event_bus.fake_event_bus import FakeEventBus
from tests.shared.infra.mock_clock import MockClock


@pytest.mark.unit
class TestAccountPasswordUpdater:
    _NEW_PASSWORD = "new_password.super_secure"
    _CHANGED_AT = DatetimeUtcPrimitivesMother.dummy()

    def setup_method(self) -> None:
        self._repository = InMemoryAccountRepository()
        self._password_manager = FakePasswordManager()
        self._event_bus = FakeEventBus()
        self._clock = MockClock()
        self._updater = AccountPasswordUpdater(
            repository=self._repository,
            password_manager=self._password_manager,
            clock=self._clock,
            event_bus=self._event_bus,
        )

    async def test_should_update_account_password(self) -> None:
        account_primitives = await self._given_an_existing_account()
        self._clock.should_generate(self._CHANGED_AT)

        await self._updater.execute(
            account_id=account_primitives["id"],
            current_password=account_primitives["password"],
            new_password=self._NEW_PASSWORD,
        )

        stored_account = await self._repository.search(AccountId(account_primitives["id"]))
        account_primitives.update({"password": self._password_manager.hash(self._NEW_PASSWORD)})
        expect(stored_account.unwrap()).to(equal(Account(**account_primitives)))

    async def test_should_publish_event_when_the_account_changes_password(self) -> None:
        account_primitives = await self._given_an_existing_account()
        self._clock.should_generate(self._CHANGED_AT)

        await self._updater.execute(
            account_id=account_primitives["id"],
            current_password=account_primitives["password"],
            new_password=self._NEW_PASSWORD,
        )

        self._event_bus.should_have_published(
            events=[
                AccountPasswordChangedMother.from_account(account=account_primitives, changed_at=self._CHANGED_AT),
            ]
        )

    async def test_should_reject_change_password_when_account_is_not_found(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()

        await async_expect(
            lambda: self._updater.execute(
                account_id=account_primitives["id"],
                current_password=account_primitives["password"],
                new_password=self._NEW_PASSWORD,
            )
        ).to(raise_error(AccountNotFound))

    async def test_should_reject_change_password_when_new_password_matches_current(self) -> None:
        account_primitives = await self._given_an_existing_account()

        await async_expect(
            lambda: self._updater.execute(
                account_id=account_primitives["id"],
                current_password=account_primitives["password"],
                new_password=account_primitives["password"],
            )
        ).to(raise_error(NewPasswordMatchesCurrent))

    async def test_should_reject_change_password_when_current_password_is_incorrect(self) -> None:
        account_primitives = await self._given_an_existing_account()

        await async_expect(
            lambda: self._updater.execute(
                account_id=account_primitives["id"],
                current_password="incorrect.password",
                new_password=self._NEW_PASSWORD,
            )
        ).to(raise_error(IncorrectPassword))

    async def _given_an_existing_account(self) -> AccountPrimitives:
        account_primitives = AccountPrimitivesMother.dummy()
        await self._repository.save(Account(**account_primitives))
        return account_primitives
