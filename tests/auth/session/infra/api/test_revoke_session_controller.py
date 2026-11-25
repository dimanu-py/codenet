from unittest.mock import AsyncMock

import pytest
from expects import equal, expect

from src.auth.session.application.session_revoker import SessionRevoker
from src.auth.session.infra.api.revoke_session_controller import RevokeSessionController


@pytest.mark.unit
@pytest.mark.asyncio
class TestRevokeSessionController:
    _response = None

    async def test_should_return_202_when_refresh_token_was_never_issued(self) -> None:
        revoker = AsyncMock(spec=SessionRevoker)
        revoker.execute.side_effect = None
        controller = RevokeSessionController(use_case=revoker)

        self._response = await controller.revoke(refresh_token="unknown-refresh-token")

        expect(self._response.status).to(equal(202))

    async def test_should_return_202_when_refresh_token_is_revoked(self) -> None:
        revoker = AsyncMock(spec=SessionRevoker)
        revoker.execute.side_effect = None
        controller = RevokeSessionController(use_case=revoker)

        self._response = await controller.revoke(refresh_token="revoked-refresh-token")

        expect(self._response.status).to(equal(202))
