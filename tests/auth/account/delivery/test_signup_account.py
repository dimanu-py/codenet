import pytest
from expects import equal, expect
from httpx import AsyncClient

from tests.auth.account.domain.mothers.account_id_primitives_mother import AccountIdPrimitivesMother


@pytest.mark.acceptance
class TestSignupAccountEndpoint:
    _ROUTE_PATH = "/app/auth/accounts"
    _A_SIGNUP_FORM = {
        "username": "username",
        "email": "username.email@gmail.com",
        "password": "password!",
    }
    _response = None

    async def test_should_signup_account_successfully(self, client: AsyncClient) -> None:
        await self._when_a_new_signup_up_form_is_submitted(client)
        self._then_a_new_account_is_signed_up()

    async def _when_a_new_signup_up_form_is_submitted(self, client: AsyncClient) -> None:
        account_id = AccountIdPrimitivesMother.any()
        self._response = await client.post(
            f"{self._ROUTE_PATH}/{account_id}",
            json=self._A_SIGNUP_FORM,
        )

    def _then_a_new_account_is_signed_up(self) -> None:
        expect(self._response.status_code).to(equal(202))
