from unittest.mock import AsyncMock

import pytest
from expects import equal, expect

from src.auth.session.application.session_refresher import RefreshTokenExpired, RefreshTokenNotFound, SessionRefresher
from src.auth.session.infra.api.refresh_session_controller import RefreshSessionController


@pytest.mark.unit
@pytest.mark.asyncio
class TestRefreshSessionController:
    _response = None

    async def test_should_return_401_when_the_refresh_token_has_expired(self) -> None:
        refresher = AsyncMock(spec=SessionRefresher)
        controller = RefreshSessionController(refresher)
        refresher.execute.side_effect = RefreshTokenExpired

        self._response = await controller.refresh(refresh_token="expired-refresh-token")

        expect(self._response.status).to(equal(401))

    async def test_should_return_401_when_refresh_token_was_never_issued(self) -> None:
        refresher = AsyncMock(spec=SessionRefresher)
        controller = RefreshSessionController(use_case=refresher)
        refresher.execute.side_effect = RefreshTokenNotFound

        self._response = await controller.refresh(refresh_token="unknown-refresh-token")

        expect(self._response.status).to(equal(401))
