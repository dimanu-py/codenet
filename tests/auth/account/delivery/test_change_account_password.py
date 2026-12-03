import pytest
from expects import equal, expect
from httpx import AsyncClient

from tests.auth.account.domain.mothers.account_id_primitives_mother import AccountIdPrimitivesMother


@pytest.mark.acceptance
class TestChangeAccountPassword:
    _response = None
    _ROUTE_PATH = "app/auth/accounts"

    _AN_USERNAME = "username"
    _AN_EMAIL = "username.email@gmail.com"
    _A_PASSWORD = "password!"

    async def test_should_change_password_of_signed_account(self, client: AsyncClient) -> None:
        access_token = await self._given_an_account_exists_with_access_token(client)
        await self._when_change_password_is_submitted(client, access_token)
        self._then_account_should_have_changed()
        await self._then_login_with_old_password_should_not_work(client)

    async def _given_an_account_exists_with_access_token(self, client: AsyncClient) -> str:
        await self._given_an_account_exists(client)
        await self._submit_authentication(
            client,
            authentication_form={
                "username": self._AN_USERNAME,
                "password": self._A_PASSWORD,
            },
        )
        return self._response.json()["data"]["access_token"]

    async def _when_change_password_is_submitted(self, client: AsyncClient, access_token: str) -> None:
        self._response = await client.patch(
            f"{self._ROUTE_PATH}/password",
            headers={"Authorization": f"Bearer {access_token}"},
            json={"current_password": self._A_PASSWORD, "new_password": "new.password!"},
        )

    def _then_account_should_have_changed(self) -> None:
        expect(self._response.status_code).to(equal(202))

    async def _then_login_with_old_password_should_not_work(self, client: AsyncClient) -> None:
        await self._submit_authentication(
            client, authentication_form={"username": self._AN_USERNAME, "password": self._A_PASSWORD}
        )
        expect(self._response.status_code).to(equal(401))

    async def _submit_authentication(self, client: AsyncClient, *, authentication_form: dict) -> None:
        self._response = await client.post(
            "/app/auth/sessions/login",
            data=authentication_form,
            headers={"Content-Type": "application/x-www-form-urlencoded"},
        )

    async def _given_an_account_exists(self, client: AsyncClient) -> None:
        account_id = AccountIdPrimitivesMother.any()
        await client.post(
            f"/app/auth/accounts/{account_id}",
            json={
                "username": self._AN_USERNAME,
                "email": self._AN_EMAIL,
                "password": self._A_PASSWORD,
            },
        )
