from expects import equal, expect
from httpx import AsyncClient

from tests.auth.session.delivery.test_session_acceptance_base import TestSessionAcceptanceBase


class TestRevokeSession(TestSessionAcceptanceBase):
    async def test_should_do_nothing_when_refresh_token_was_never_issued(self, client: AsyncClient) -> None:
        await self._when_a_never_issued_refresh_token_gets_revoked(client)
        self._then_there_is_no_op_and_response_appears_as_success()

    async def _when_a_never_issued_refresh_token_gets_revoked(self, client: AsyncClient) -> None:
        self._response = await client.put(f"{self._ROUTE_PATH}/revoke", json={"refresh_token": "unknown-refresh-token"})

    def _then_there_is_no_op_and_response_appears_as_success(self) -> None:
        expect(self._response.status_code).to(equal(202))
