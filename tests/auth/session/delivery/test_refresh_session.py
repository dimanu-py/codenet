import pytest
from expects import equal, expect
from httpx import AsyncClient


@pytest.mark.acceptance
class TestRefreshSession:
    _ROUTE_PATH = "/app/auth/sessions"

    _response = None

    async def test_should_reject_a_refresh_token_that_was_never_issued(self, client: AsyncClient) -> None:
        await self._when_a_new_refresh_token_is_requested(client)
        self._then_invalid_token_error_should_raise()

    async def _when_a_new_refresh_token_is_requested(self, client: AsyncClient) -> None:
        unknown_refresh_token = "unknown-refresh-token"
        self._response = await client.post(
            f"{self._ROUTE_PATH}/refresh",
            json={"refresh_token": unknown_refresh_token},
        )

    def _then_invalid_token_error_should_raise(self) -> None:
        expect(self._response.status_code).to(equal(401))
