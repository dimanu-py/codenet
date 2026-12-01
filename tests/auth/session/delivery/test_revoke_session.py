from expects import equal, expect
from httpx import AsyncClient

from tests.auth.session.delivery.test_session_acceptance_base import TestSessionAcceptanceBase


class TestRevokeSession(TestSessionAcceptanceBase):
    async def test_should_revoke_an_active_refresh_token(self, client: AsyncClient) -> None:
        active_refresh_token = await self._given_an_active_refresh_token_exists(client)
        await self._when_the_token_gets_revoked(client, refresh_token=active_refresh_token)
        self._then_token_gets_revoked()
        await self._then_token_cannot_be_refreshed(client, refresh_token=active_refresh_token)

    async def test_should_revoke_single_session_and_not_affect_existing_account_sessions(
        self, client: AsyncClient
    ) -> None:
        first_active_refresh_token = await self._given_an_active_refresh_token_exists(client)
        second_active_refresh_token = await self._given_an_active_refresh_token_exists(client)
        await self._when_the_token_gets_revoked(client, refresh_token=first_active_refresh_token)
        self._then_token_gets_revoked()
        await self._then_token_can_still_be_refreshed(client, refresh_token=second_active_refresh_token)

    async def test_should_reject_empty_token(self, client: AsyncClient) -> None:
        await self._when_the_token_gets_revoked(client, refresh_token="")
        self._then_token_is_rejected()

    async def _given_an_active_refresh_token_exists(self, client: AsyncClient) -> str:
        await self._given_an_account_exists(client)
        await self._submit_authentication(
            client,
            authentication_form={
                "username": self._AN_USERNAME,
                "password": self._A_PASSWORD,
            },
        )
        return self._response.json()["data"]["refresh_token"]

    async def _when_the_token_gets_revoked(self, client: AsyncClient, *, refresh_token: str) -> None:
        self._response = await client.put(f"{self._ROUTE_PATH}/revoke", json={"refresh_token": refresh_token})

    def _then_token_gets_revoked(self) -> None:
        expect(self._response.status_code).to(equal(202))

    async def _then_token_cannot_be_refreshed(self, client: AsyncClient, *, refresh_token: str) -> None:
        await self._submit_refresh_token(client, refresh_token=refresh_token)
        expect(self._response.status_code).to(equal(401))

    async def _then_token_can_still_be_refreshed(self, client: AsyncClient, *, refresh_token: str) -> None:
        await self._submit_refresh_token(client, refresh_token=refresh_token)
        expect(self._response.status_code).to(equal(200))

    def _then_token_is_rejected(self) -> None:
        expect(self._response.status_code).to(equal(422))
