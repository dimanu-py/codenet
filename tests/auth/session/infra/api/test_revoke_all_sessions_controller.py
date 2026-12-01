from unittest.mock import AsyncMock

import pytest
from expects import equal, expect

from src.auth.session.application.all_sessions_revoker import AllSessionsRevoker
from src.auth.session.infra.api.revoke_all_sessions_controller import RevokeAllSessionsController


@pytest.mark.unit
class TestRevokeAllSessionsController:
    _response = None

    async def test_should_revoke_all_sessions(self) -> None:
        sessions_revoker = AsyncMock(spec=AllSessionsRevoker)
        sessions_revoker.execute.return_value = None
        controller = RevokeAllSessionsController(sessions_revoker)

        self._response = await controller.revoke_all(account_id="an-account-id")

        expect(self._response.status).to(equal(202))
        sessions_revoker.execute.assert_awaited_once()
