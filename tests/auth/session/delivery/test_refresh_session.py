from expects import equal, expect, have_keys
from httpx import AsyncClient

from tests.auth.session.delivery.test_session_acceptance_base import TestSessionAcceptanceBase


class TestRefreshSession(TestSessionAcceptanceBase):
    async def test_should_refresh_the_session_when_refresh_token_is_valid(self, client: AsyncClient) -> None:
        previous_refresh_token = await self._given_a_refresh_token_was_issued_before(client)
        await self._when_a_new_refresh_token_is_requested(client, refresh_token=previous_refresh_token)
        self._then_a_new_access_and_refresh_token_should_be_issued()

    async def test_should_reject_a_refresh_token_that_was_never_issued(self, client: AsyncClient) -> None:
        await self._when_a_never_issued_refresh_token_is_submitted(client)
        self._then_invalid_token_error_should_raise()

    async def test_should_reject_an_already_rotated_refresh_token(self, client: AsyncClient) -> None:
        previous_refresh_token = await self._given_a_refresh_token_was_issued_before(client)
        await self._when_a_new_refresh_token_is_requested(client, refresh_token=previous_refresh_token)
        await self._when_an_used_refresh_token_is_sent_again(client, refresh_token=previous_refresh_token)
        self._then_invalid_token_error_should_raise()

    async def _given_a_refresh_token_was_issued_before(self, client: AsyncClient) -> str:
        await self._given_an_account_exists(client)
        await self._submit_authentication(
            client,
            authentication_form={
                "username": self._AN_USERNAME,
                "password": self._A_PASSWORD,
            },
        )
        return self._response.json()["data"]["refresh_token"]

    async def _when_a_new_refresh_token_is_requested(self, client: AsyncClient, *, refresh_token: str) -> None:
        await self._submit_refresh_token(client, refresh_token=refresh_token)

    async def _when_an_used_refresh_token_is_sent_again(self, client: AsyncClient, *, refresh_token: str) -> None:
        await self._submit_refresh_token(client, refresh_token=refresh_token)

    async def _when_a_never_issued_refresh_token_is_submitted(self, client: AsyncClient) -> None:
        unknown_refresh_token = "unknown-refresh-token"
        await self._submit_refresh_token(client, refresh_token=unknown_refresh_token)

    def _then_a_new_access_and_refresh_token_should_be_issued(self) -> None:
        expect(self._response.status_code).to(equal(200))
        expect(self._response.json()["data"]).to(have_keys("access_token", "token_type", "expires_in", "refresh_token"))

    def _then_invalid_token_error_should_raise(self) -> None:
        expect(self._response.status_code).to(equal(401))

    async def _submit_refresh_token(self, client: AsyncClient, *, refresh_token: str) -> None:
        self._response = await client.post(
            f"{self._ROUTE_PATH}/refresh",
            json={"refresh_token": refresh_token},
        )
