from datetime import timedelta

import pytest
from expects import equal, expect, have_keys

from src.auth.account.domain.account import Account
from src.auth.session.application.session_creator import SessionCreator
from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.shared.domain.exceptions.domain_error import InvalidCredentials
from tests.auth.account.domain.mothers.account_primitives_mother import AccountPrimitivesMother
from tests.auth.account.infra.persistence.in_memory_account_repository import InMemoryAccountRepository
from tests.auth.session.domain.mothers.session_id_primitives_mother import SessionIdPrimitivesMother
from tests.auth.session.infra.fake_access_token_issuer import FakeAccessTokenIssuer
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.persistence.in_memory_session_repository import InMemorySessionRepository
from tests.auth.shared.infra.fake_password_manager import FakePasswordManager
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.mock_clock import MockClock
from tests.shared.infra.mock_uuid_generator import MockUuidGenerator


@pytest.mark.unit
class TestSessionCreator:
    _EXISTING_ACCOUNT = AccountPrimitivesMother.dummy()
    _AN_ACCESS_TOKEN = {
        "access_token": "ee9c873b-3ec4-4ece-8fe7-4eb8734cacde",
        "token_type": "bearer",
        "expires_in": 3600,
    }
    _A_REFRESH_TOKEN = "a_refresh_token"
    _ANY_TIME = DatetimeUtcPrimitivesMother.dummy()
    _A_SESSION_ID = SessionIdPrimitivesMother.any()
    _SESSION_EXPIRATION_TTL_DAYS = 30

    def setup_method(self) -> None:
        self._access_token_issuer = FakeAccessTokenIssuer(self._AN_ACCESS_TOKEN)
        self._account_repository = InMemoryAccountRepository()
        self._session_repository = InMemorySessionRepository()
        self._clock = MockClock()
        self._id_generator = MockUuidGenerator()
        self._refresh_token_issuer = FakeRefreshTokenIssuer(self._A_REFRESH_TOKEN)
        self._authenticator = SessionCreator(
            password_verifier=FakePasswordManager(),
            access_token_issuer=self._access_token_issuer,
            account_repository=self._account_repository,
            refresh_token_issuer=self._refresh_token_issuer,
            session_repository=self._session_repository,
            clock=self._clock,
            id_generator=self._id_generator,
        )

    @pytest.mark.parametrize(
        "identification",
        [
            pytest.param(_EXISTING_ACCOUNT["email"], id="identified_with_email"),
            pytest.param(_EXISTING_ACCOUNT["username"], id="identified_with_username"),
        ],
    )
    async def test_should_generate_an_access_token_for_an_account_with_valid_credentials(
        self, identification: str
    ) -> None:
        await self._given_a_signed_up_account()
        self._should_generate_creation_time()
        self._should_generate_session_id()

        issued_token = await self._authenticator.execute(
            identification=identification, password=self._EXISTING_ACCOUNT["password"]
        )

        expect(issued_token).to(have_keys(self._AN_ACCESS_TOKEN))

    @pytest.mark.parametrize(
        "identification",
        [
            pytest.param(_EXISTING_ACCOUNT["email"], id="identified_with_email"),
            pytest.param(_EXISTING_ACCOUNT["username"], id="identified_with_username"),
        ],
    )
    async def test_should_generate_a_refresh_token_for_an_account_with_valid_credentials(
        self, identification: str
    ) -> None:
        await self._given_a_signed_up_account()
        self._should_generate_creation_time()
        self._should_generate_session_id()

        issued_token = await self._authenticator.execute(
            identification=identification, password=self._EXISTING_ACCOUNT["password"]
        )

        expect(issued_token).to(have_keys({"refresh_token": self._A_REFRESH_TOKEN}))

    async def test_should_store_session_with_refresh_token(self) -> None:
        await self._given_a_signed_up_account()
        self._should_generate_creation_time()
        self._should_generate_session_id()

        session_token = await self._authenticator.execute(
            identification=self._EXISTING_ACCOUNT["email"], password=self._EXISTING_ACCOUNT["password"]
        )

        hashed_refresh_token = self._refresh_token_issuer.hash(session_token["refresh_token"])
        stored_session = await self._session_repository.search(SessionRefreshToken(hashed_refresh_token))
        expect(stored_session.unwrap()).to(
            equal(
                Session(
                    id=self._A_SESSION_ID,
                    account_id=self._EXISTING_ACCOUNT["id"],
                    refresh_token=hashed_refresh_token,
                    created_at=self._ANY_TIME,
                    expires_at=self._ANY_TIME + timedelta(days=self._SESSION_EXPIRATION_TTL_DAYS),
                    revoked_at=None,
                    previous_session_id=None,
                )
            )
        )

    async def test_should_issue_token_using_account_id_instead_of_login_identification(self) -> None:
        await self._given_a_signed_up_account()
        self._should_generate_creation_time()
        self._should_generate_session_id()

        await self._authenticator.execute(
            identification=self._EXISTING_ACCOUNT["email"], password=self._EXISTING_ACCOUNT["password"]
        )

        expect(self._access_token_issuer.received_account_id).to(equal(self._EXISTING_ACCOUNT["id"]))

    async def test_should_not_allow_to_authenticate_when_password_is_not_correct(self) -> None:
        await self._given_a_signed_up_account()
        wrong_password = "a-different-password"

        await async_expect(
            lambda: self._authenticator.execute(identification=self._EXISTING_ACCOUNT["email"], password=wrong_password)
        ).to(raise_error(InvalidCredentials))

    async def test_should_not_allow_to_authenticate_when_account_with_given_email_is_not_signed_up(self) -> None:
        await async_expect(
            lambda: self._authenticator.execute(
                identification=self._EXISTING_ACCOUNT["email"], password=self._EXISTING_ACCOUNT["password"]
            )
        ).to(raise_error(InvalidCredentials))

    async def _given_a_signed_up_account(self) -> None:
        await self._account_repository.save(Account(**self._EXISTING_ACCOUNT))

    def _should_generate_creation_time(self) -> None:
        self._clock.should_generate(self._ANY_TIME)

    def _should_generate_session_id(self) -> None:
        self._id_generator.should_generate(self._A_SESSION_ID)
