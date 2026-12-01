import pytest
from expects import equal, expect
from fastapi.security import HTTPAuthorizationCredentials

from src.auth.session.delivery.current_account_id import (
    InvalidClaimShape,
    TokenNotProvided,
    resolve_account_id,
)
from tests.auth.session.infra.fake_token_verifier import FakeTokenVerifier
from tests.shared.expects.matchers import async_expect, raise_error


@pytest.mark.unit
class TestCurrentAccountId:
    _AN_ACCOUNT_ID = "account-1"
    _A_TOKEN = "a-valid-token"
    _VALID_CLAIMS: dict[str, str | int] = {"sub": _AN_ACCOUNT_ID, "iat": 1000, "exp": 2000}

    def setup_method(self) -> None:
        self._verifier = FakeTokenVerifier(self._VALID_CLAIMS)

    async def test_should_reject_request_without_token(self) -> None:
        await async_expect(lambda: resolve_account_id(verifier=self._verifier, token=None)).to(
            raise_error(TokenNotProvided)
        )

    async def test_should_return_account_id_from_valid_claims(self) -> None:
        token = HTTPAuthorizationCredentials(scheme="Bearer", credentials=self._A_TOKEN)

        account_id = resolve_account_id(verifier=self._verifier, token=token)

        expect(account_id).to(equal(self._AN_ACCOUNT_ID))

    async def test_should_reject_claims_that_do_not_match_expected_shape(self) -> None:
        self._verifier = FakeTokenVerifier({"sub": self._AN_ACCOUNT_ID})
        token = HTTPAuthorizationCredentials(scheme="Bearer", credentials=self._A_TOKEN)

        await async_expect(lambda: resolve_account_id(verifier=self._verifier, token=token)).to(
            raise_error(InvalidClaimShape)
        )
