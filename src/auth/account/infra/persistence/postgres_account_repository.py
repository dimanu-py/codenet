from typing import override

from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from src.auth.account.application.account_signup import AccountEmailAlreadyExists, AccountUsernameAlreadyExists
from src.auth.account.domain.account import Account
from src.auth.account.domain.account_id import AccountId
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.account.domain.accounts import Accounts
from src.auth.account.infra.persistence.account_model import AccountModel
from src.shared.domain.criteria.criteria import Criteria
from src.shared.domain.value_objects.optional import Optional
from src.shared.infra.criteria.criteria_to_sqlalchemy_converter import CriteriaToSqlalchemyConverter


class PostgresAccountRepository(AccountRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @override
    async def save(self, account: Account) -> None:
        account_to_save = AccountModel.from_domain(account)
        self._session.add(account_to_save)
        try:
            await self._session.flush()
        except IntegrityError as error:
            if self._is_email_unique_constraint_violation(error):
                raise AccountEmailAlreadyExists() from error
            if self._is_username_unique_constraint_violation(error):
                raise AccountUsernameAlreadyExists() from error
            raise error

    @override
    async def matching(self, criteria: Criteria) -> Accounts:
        converter = CriteriaToSqlalchemyConverter()
        query = converter.convert(AccountModel, criteria)
        accounts = await self._session.scalars(query)
        return Accounts([account.to_domain() for account in accounts])

    @override
    async def search(self, account_id: AccountId) -> Optional[Account]:
        stored_account = await self._session.get(AccountModel, account_id.value)
        return Optional.lift(stored_account, lambda model: model.to_domain())

    @override
    async def update(self, account: Account) -> None:
        stored_account = await self._session.get(AccountModel, account.id.value)
        if not stored_account:
            return
        stored_account.update_from_domain(account)
        self._session.add(stored_account)
        await self._session.flush()

    @staticmethod
    def _is_email_unique_constraint_violation(error: IntegrityError) -> bool:
        error_message = str(error.orig)
        return "accounts_email_key" in error_message

    @staticmethod
    def _is_username_unique_constraint_violation(error: IntegrityError) -> bool:
        error_message = str(error.orig)
        return "accounts_username_key" in error_message
