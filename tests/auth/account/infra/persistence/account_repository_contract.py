import pytest
from expects import be_empty, be_false, be_true, equal, expect

from src.auth.account.application.account_signup import AccountEmailAlreadyExists, AccountUsernameAlreadyExists
from src.auth.account.domain.account import Account, AccountPrimitives
from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.account.domain.accounts import Accounts
from src.shared.domain.criteria.operator import Operator
from tests.auth.account.domain.mothers.account_id_primitives_mother import AccountIdPrimitivesMother
from tests.auth.account.domain.mothers.account_primitives_mother import AccountPrimitivesMother
from tests.shared.domain.criteria.mothers.criteria_mother import CriteriaMother
from tests.shared.expects.matchers import async_expect, raise_error


class AccountRepositoryContract:
    @pytest.fixture
    def repository(self) -> AccountRepository:
        raise NotImplementedError()

    async def _get_saved_account(self, account_id: AccountId) -> Account | None:
        raise NotImplementedError()

    @pytest.fixture
    async def existing_account(self, repository: AccountRepository) -> AccountPrimitives:
        account_primitives = AccountPrimitivesMother.dummy()
        await repository.save(Account(**account_primitives))
        return account_primitives

    async def test_should_save_and_find_stored_account(self, repository: AccountRepository) -> None:
        account = Account(**AccountPrimitivesMother.dummy())

        await repository.save(account)
        saved_account = await repository.search(account.id)

        expect(saved_account.is_empty()).to(be_false)
        expect(account).to(equal(saved_account.unwrap()))

    async def test_should_match_an_existing_account_based_on_criteria(
        self, repository: AccountRepository, existing_account: AccountPrimitives
    ) -> None:
        criteria = CriteriaMother.with_single_filter(
            field="username", operator=Operator.EQUALS, value=existing_account["username"]
        )

        searched_accounts = await repository.matching(criteria)

        expect(searched_accounts).to(equal(Accounts([Account(**existing_account)])))

    async def test_should_return_empty_list_if_no_accounts_match_criteria(self, repository: AccountRepository) -> None:
        criteria = CriteriaMother.empty()

        searched_accounts = await repository.matching(criteria)

        expect(searched_accounts).to(be_empty)

    async def test_should_not_allow_to_store_account_with_duplicated_email(
        self, repository: AccountRepository, existing_account: AccountPrimitives
    ) -> None:
        account_with_duplicated_email = Account(**AccountPrimitivesMother.sharing_email_with(existing_account))

        await async_expect(lambda: repository.save(account_with_duplicated_email)).to(
            raise_error(AccountEmailAlreadyExists)
        )

    async def test_should_not_allow_to_store_account_with_duplicated_username(
        self, repository: AccountRepository, existing_account: AccountPrimitives
    ) -> None:
        account_with_duplicated_username = Account(**AccountPrimitivesMother.sharing_username_with(existing_account))

        await async_expect(lambda: repository.save(account_with_duplicated_username)).to(
            raise_error(AccountUsernameAlreadyExists)
        )

    async def test_should_return_empty_when_no_account_is_found(self, repository: AccountRepository) -> None:
        non_existing_account_id = AccountId(AccountIdPrimitivesMother.any())

        account = await repository.search(non_existing_account_id)

        expect(account.is_empty()).to(be_true)

    async def test_should_update_existing_account(
        self, repository: AccountRepository, existing_account: AccountPrimitives
    ) -> None:
        existing_account.update({"password": "new.password"})
        updated_account = Account(**existing_account)

        await repository.update(updated_account)

        stored_account = await repository.search(updated_account.id)
        expect(stored_account.is_empty()).to(be_false)
        expect(stored_account.unwrap()).to(equal(updated_account))

    async def test_should_not_update_non_existing_account(self, repository: AccountRepository) -> None:
        non_existing_account = Account(**AccountPrimitivesMother.dummy())

        await repository.update(non_existing_account)

        stored_account = await repository.search(non_existing_account.id)
        expect(stored_account.is_empty()).to(be_true)
