from expects import equal, expect
from httpx import AsyncClient

from tests.auth.session.delivery.test_session_acceptance_base import TestSessionAcceptanceBase


class TestRevokeAllSessions(TestSessionAcceptanceBase):
    async def test_should_revoke_all_sessions(self, client: AsyncClient) -> None:
        await self._given_an_account_exists(client)
        first_active_token = await self._given_an_account_has_an_access_token(client)
        second_active_token = await self._given_an_account_has_an_access_token(client)
        await self._when_all_sessions_are_revoked(client, token=first_active_token)
        self._then_sessions_are_revoked()
        await self._then_session_cannot_be_refreshed(client, token=first_active_token)
        await self._then_session_cannot_be_refreshed(client, token=second_active_token)

    async def _given_an_account_has_an_access_token(self, client: AsyncClient) -> dict:
        await self._submit_authentication(
            client,
            authentication_form={
                "username": self._AN_USERNAME,
                "password": self._A_PASSWORD,
            },
        )
        return self._response.json()["data"]

    async def _when_all_sessions_are_revoked(self, client: AsyncClient, token: dict) -> None:
        self._response = await client.post(
            f"{self._ROUTE_PATH}/revoke-all", headers={"Authorization": f"Bearer {token['access_token']}"}
        )

    def _then_sessions_are_revoked(self) -> None:
        expect(self._response.status_code).to(equal(202))

    async def _then_session_cannot_be_refreshed(self, client: AsyncClient, token: dict) -> None:
        await self._submit_refresh_token(client, refresh_token=token["refresh_token"])
