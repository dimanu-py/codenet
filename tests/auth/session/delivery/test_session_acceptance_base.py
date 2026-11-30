import pytest
from httpx import AsyncClient

from tests.auth.account.domain.mothers.account_id_primitives_mother import AccountIdPrimitivesMother


@pytest.mark.acceptance
@pytest.mark.asyncio
class TestSessionAcceptanceBase:
    _ROUTE_PATH = "/app/auth/sessions"
    _response = None

    _AN_USERNAME = "username"
    _AN_EMAIL = "username.email@gmail.com"
    _A_PASSWORD = "password!"

    async def _submit_authentication(self, client: AsyncClient, *, authentication_form: dict) -> None:
        self._response = await client.post(
            f"{self._ROUTE_PATH}/login",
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

    async def _submit_refresh_token(self, client: AsyncClient, *, refresh_token: str) -> None:
        self._response = await client.post(
            f"{self._ROUTE_PATH}/refresh",
            json={"refresh_token": refresh_token},
        )
