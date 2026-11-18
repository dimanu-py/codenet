from datetime import datetime, timedelta

import pytest
from expects import equal, expect, have_keys

from src.auth.session.application.session_authenticator import InvalidCredentials, SessionAuthenticator
from src.auth.session.domain.session import SessionPrimitives
from tests.auth.account.domain.mothers.account_primitives_mother import AccountPrimitivesMother
from tests.auth.account.infra.persistence.mock_account_repository import MockAccountRepository
from tests.auth.session.infra.fake_access_token_issuer import FakeAccessTokenIssuer
from tests.auth.session.infra.fake_refresh_token_issuer import FakeRefreshTokenIssuer
from tests.auth.session.infra.mock_session_repository import MockSessionRepository
from tests.auth.shared.infra.fake_password_manager import FakePasswordManager
from tests.shared.expects.matchers import async_expect, raise_error
from tests.shared.infra.mock_clock import MockClock
from tests.shared.infra.mock_uuid_generator import MockUuidGenerator


@pytest.mark.unit
@pytest.mark.asyncio
class TestSessionAuthenticator:
    _EXISTING_ACCOUNT = AccountPrimitivesMother.dummy()
    _AN_ACCESS_TOKEN = {
        "access_token": "ee9c873b-3ec4-4ece-8fe7-4eb8734cacde",
        "token_type": "bearer",
        "expires_in": 3600,
    }
    _A_REFRESH_TOKEN = {"refresh_token": "a_refresh_token"}

    def setup_method(self) -> None:
        self._access_token_issuer = FakeAccessTokenIssuer(self._AN_ACCESS_TOKEN)
        self._account_repository = MockAccountRepository()
        self._session_repository = MockSessionRepository()
        self._clock = MockClock()
        self._id_generator = MockUuidGenerator()
        self._authenticator = SessionAuthenticator(
            password_verifier=FakePasswordManager(),
            access_token_issuer=self._access_token_issuer,
            account_repository=self._account_repository,
            refresh_token_issuer=FakeRefreshTokenIssuer(self._A_REFRESH_TOKEN),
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
        self._should_find_signed_up_account()
        self._clock.should_generate(datetime.now())
        self._id_generator.should_generate("11f77f54-d40f-4478-8f0b-fba64867624e")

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
        self._should_find_signed_up_account()
        self._clock.should_generate(datetime.now())
        self._id_generator.should_generate("11f77f54-d40f-4478-8f0b-fba64867624e")

        issued_token = await self._authenticator.execute(
            identification=identification, password=self._EXISTING_ACCOUNT["password"]
        )

        expect(issued_token).to(have_keys(self._A_REFRESH_TOKEN))

    async def test_should_store_session_with_refresh_token(self) -> None:
        self._should_find_signed_up_account()
        refresh_token_creation = datetime.now()
        self._clock.should_generate(refresh_token_creation)
        session_id = "11f77f54-d40f-4478-8f0b-fba64867624e"
        self._id_generator.should_generate(session_id)

        issued_token = await self._authenticator.execute(
            identification=self._EXISTING_ACCOUNT["email"], password=self._EXISTING_ACCOUNT["password"]
        )

        session = SessionPrimitives(
            id=session_id,
            account_id=self._EXISTING_ACCOUNT["id"],
            refresh_token=issued_token["refresh_token"],
            created_at=refresh_token_creation,
            expires_at=refresh_token_creation + timedelta(days=30),
        )
        self._should_have_saved_session(session)

    async def test_should_issue_token_using_account_id_instead_of_login_identification(self) -> None:
        self._should_find_signed_up_account()
        self._clock.should_generate(datetime.now())
        self._id_generator.should_generate("11f77f54-d40f-4478-8f0b-fba64867624e")

        await self._authenticator.execute(
            identification=self._EXISTING_ACCOUNT["email"], password=self._EXISTING_ACCOUNT["password"]
        )

        expect(self._access_token_issuer.received_account_id).to(equal(self._EXISTING_ACCOUNT["id"]))

    async def test_should_not_allow_to_authenticate_when_password_is_not_correct(self) -> None:
        self._should_find_signed_up_account()
        wrong_password = "a-different-password"

        await async_expect(
            lambda: self._authenticator.execute(identification=self._EXISTING_ACCOUNT["email"], password=wrong_password)
        ).to(raise_error(InvalidCredentials))

    async def test_should_not_allow_to_authenticate_when_account_with_given_email_is_not_signed_up(self) -> None:
        self._should_not_find_signed_up_account()

        await async_expect(
            lambda: self._authenticator.execute(
                identification=self._EXISTING_ACCOUNT["email"], password=self._EXISTING_ACCOUNT["password"]
            )
        ).to(raise_error(InvalidCredentials))

    def _should_not_find_signed_up_account(self) -> None:
        self._account_repository.should_not_match_criteria()

    def _should_find_signed_up_account(self) -> None:
        self._account_repository.should_match_criteria_with_successive_calls(self._EXISTING_ACCOUNT)

    def _should_have_saved_session(self, session: SessionPrimitives) -> None:
        self._session_repository.should_have_saved(session)
