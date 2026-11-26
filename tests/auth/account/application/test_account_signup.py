import pytest

from src.auth.account.application.account_signup import (
    AccountEmailAlreadyExists,
    AccountSignup,
    AccountUsernameAlreadyExists,
)
from src.auth.account.domain.account import Account, AccountPrimitives
from src.auth.account.domain.account_signed_up import AccountSignedUp
from tests.auth.account.domain.mothers.account_primitives_mother import AccountPrimitivesMother
from tests.auth.account.domain.mothers.account_signed_up_mother import AccountSignedUpMother
from tests.auth.account.infra.persistence.in_memory_account_repository import InMemoryAccountRepository
from tests.auth.shared.infra.fake_password_manager import FakePasswordManager
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.event_bus.fake_event_bus import FakeEventBus
from tests.shared.infra.mock_clock import MockClock


@pytest.mark.unit
class TestAccountSignup:
    def setup_method(self) -> None:
        self._repository = InMemoryAccountRepository()
        self._clock = MockClock()
        self._password_hasher = FakePasswordManager()
        self._event_bus = FakeEventBus()
        self._signup = AccountSignup(
            repository=self._repository,
            password_hasher=self._password_hasher,
            clock=self._clock,
            event_bus=self._event_bus,
        )

    async def test_should_signup_a_new_account(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()
        self._clock.should_generate(account_primitives["created_at"])

        await self._signup.execute(
            account_id=account_primitives["id"],
            username=account_primitives["username"],
            email=account_primitives["email"],
            plain_password=account_primitives["password"],
        )

    async def test_should_publish_event_when_a_new_account_is_signed_up(self) -> None:
        account_primitives = AccountPrimitivesMother.dummy()
        self._clock.should_generate(account_primitives["created_at"])

        await self._signup.execute(
            account_id=account_primitives["id"],
            username=account_primitives["username"],
            email=account_primitives["email"],
            plain_password=account_primitives["password"],
        )

        self._should_have_published_event(AccountSignedUpMother.from_account(account_primitives))

    async def test_should_reject_account_with_already_registered_email(self) -> None:
        existing_account_primitives = await self._given_an_existing_account()
        new_account_primitives = AccountPrimitivesMother.sharing_email_with(existing_account_primitives)
        self._clock.should_generate(existing_account_primitives["created_at"])

        await async_expect(
            lambda: self._signup.execute(
                account_id=new_account_primitives["id"],
                username=new_account_primitives["username"],
                email=new_account_primitives["email"],
                plain_password=new_account_primitives["password"],
            )
        ).to(raise_error(AccountEmailAlreadyExists))

        self._should_have_not_published_event()

    async def test_should_not_allow_to_signup_account_with_already_registered_username(self) -> None:
        existing_account_primitives = await self._given_an_existing_account()
        new_account_primitives = AccountPrimitivesMother.sharing_username_with(existing_account_primitives)
        self._clock.should_generate(existing_account_primitives["created_at"])

        await async_expect(
            lambda: self._signup.execute(
                account_id=new_account_primitives["id"],
                username=new_account_primitives["username"],
                email=new_account_primitives["email"],
                plain_password=new_account_primitives["password"],
            )
        ).to(raise_error(AccountUsernameAlreadyExists))

        self._should_have_not_published_event()

    async def _given_an_existing_account(self) -> AccountPrimitives:
        existing_account_primitives = AccountPrimitivesMother.dummy()
        await self._repository.save(Account(**existing_account_primitives))
        return existing_account_primitives

    def _should_have_published_event(self, event: AccountSignedUp) -> None:
        self._event_bus.should_have_published([event])

    def _should_have_not_published_event(self) -> None:
        self._event_bus.should_have_no_events()
