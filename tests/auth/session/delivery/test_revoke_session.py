from expects import equal, expect
from httpx import AsyncClient

from tests.auth.session.delivery.test_session_acceptance_base import TestSessionAcceptanceBase


class TestRevokeSession(TestSessionAcceptanceBase):
    async def test_should_revoke_an_active_refresh_token(self, client: AsyncClient) -> None:
        active_refresh_token = await self._given_an_active_refresh_token_exists(client)
        await self._when_the_token_gets_revoked(client, refresh_token=active_refresh_token)
        self._then_token_gets_revoked()
        await self._then_token_cannot_be_refreshed(client, refresh_token=active_refresh_token)

    async def test_should_do_nothing_when_refresh_token_was_never_issued(self, client: AsyncClient) -> None:
        await self._when_a_never_issued_refresh_token_gets_revoked(client)
        self._then_there_is_no_op_and_response_appears_as_success()

    async def test_should_do_nothing_when_refresh_token_is_revoked(self, client: AsyncClient) -> None:
        revoked_refresh_token = await self._given_a_session_was_revoked(client)
        await self._when_the_revoked_token_gets_revoked_again(client, refresh_token=revoked_refresh_token)
        self._then_there_is_no_op_and_response_appears_as_success()
        await self._then_token_cannot_be_refreshed(client, refresh_token=revoked_refresh_token)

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

    async def _given_a_session_was_revoked(self, client: AsyncClient) -> str:
        await self._given_an_account_exists(client)
        await self._submit_authentication(
            client,
            authentication_form={
                "username": self._AN_USERNAME,
                "password": self._A_PASSWORD,
            },
        )
        first_refresh_token = self._response.json()["data"]["refresh_token"]
        await client.post(f"{self._ROUTE_PATH}/refresh", json={"refresh_token": first_refresh_token})
        return first_refresh_token

    async def _when_the_token_gets_revoked(self, client: AsyncClient, *, refresh_token: str) -> None:
        self._response = await client.put(f"{self._ROUTE_PATH}/revoke", json={"refresh_token": refresh_token})

    async def _when_a_never_issued_refresh_token_gets_revoked(self, client: AsyncClient) -> None:
        self._response = await client.put(f"{self._ROUTE_PATH}/revoke", json={"refresh_token": "unknown-refresh-token"})

    async def _when_the_revoked_token_gets_revoked_again(self, client: AsyncClient, *, refresh_token: str) -> None:
        self._response = await client.put(f"{self._ROUTE_PATH}/revoke", json={"refresh_token": refresh_token})

    def _then_there_is_no_op_and_response_appears_as_success(self) -> None:
        expect(self._response.status_code).to(equal(202))

    def _then_token_gets_revoked(self) -> None:
        expect(self._response.status_code).to(equal(202))

    async def _then_token_cannot_be_refreshed(self, client: AsyncClient, *, refresh_token: str) -> None:
        response = await client.post(f"{self._ROUTE_PATH}/refresh", json={"refresh_token": refresh_token})
        expect(response.status_code).to(equal(401))

    async def _then_token_can_still_be_refreshed(self, client: AsyncClient, *, refresh_token: str) -> None:
        response = await client.post(f"{self._ROUTE_PATH}/refresh", json={"refresh_token": refresh_token})
        expect(response.status_code).to(equal(200))
