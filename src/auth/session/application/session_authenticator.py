from typing import TypedDict

from src.auth.account.domain.account import Account
from src.auth.account.domain.account_repository import AccountRepository
from src.auth.session.domain.access_token_issuer import AccessTokenIssuer
from src.auth.session.domain.account_by_login_identifier_criteria import AccountByLoginIdentifierCriteria
from src.auth.session.domain.refresh_token_issuer import RefreshTokenIssuer
from src.auth.session.domain.session import Session
from src.auth.session.domain.session_repository import SessionRepository
from src.auth.shared.domain.password_manager import PasswordManager
from src.shared.domain.clock import Clock
from src.shared.domain.exceptions.domain_error import DomainError
from src.shared.domain.uuid_generator import UuidGenerator


class SessionToken(TypedDict):
    access_token: str
    token_type: str
    expires_in: int
    refresh_token: str


class SessionAuthenticator:
    def __init__(
        self,
        password_verifier: PasswordManager,
        access_token_issuer: AccessTokenIssuer,
        account_repository: AccountRepository,
        refresh_token_issuer: RefreshTokenIssuer,
        clock: Clock,
        id_generator: UuidGenerator,
        session_repository: SessionRepository,
    ) -> None:
        self._password_verifier = password_verifier
        self._access_token_issuer = access_token_issuer
        self._account_repository = account_repository
        self._refresh_token_issuer = refresh_token_issuer
        self._session_repository = session_repository
        self._clock = clock
        self._id_generator = id_generator

    async def execute(self, identification: str, password: str) -> SessionToken:
        existing_account = await self._ensure_account_exists_with_identification(identification)
        self._ensure_introduced_password_is_correct(password, existing_account)
        access_token = self._issue_access_token_for(existing_account)
        refresh_token = self._issue_refresh_token()
        await self._store_refresh_token_for(existing_account, refresh_token)
        return SessionToken(**access_token, refresh_token=refresh_token)

    def _ensure_introduced_password_is_correct(self, password: str, account: Account) -> None:
        if account.password_is_incorrect(password, self._password_verifier):
            raise InvalidCredentials()

    def _issue_access_token_for(self, account: Account) -> dict:
        return self._access_token_issuer.generate_token(account.id.value)

    async def _ensure_account_exists_with_identification(self, identification: str) -> Account:
        criteria = AccountByLoginIdentifierCriteria.for_login_identifier(login=identification)
        candidate_accounts = await self._account_repository.matching(criteria)
        if candidate_accounts.has_accounts():
            return candidate_accounts.first()
        raise InvalidCredentials()

    def _issue_refresh_token(self) -> str:
        return self._refresh_token_issuer.generate()

    async def _store_refresh_token_for(self, account: Account, refresh_token: str) -> None:
        session = Session.start(
            session_id=self._id_generator.random(),
            account_id=account.id.value,
            refresh_token=self._refresh_token_issuer.hash(refresh_token),
            created_at=self._clock.now(),
        )
        await self._session_repository.save(session)


class InvalidCredentials(DomainError):
    def __init__(self) -> None:
        super().__init__(
            message="Invalid credentials",
            error_type="invalid_credentials",
        )
