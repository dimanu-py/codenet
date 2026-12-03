from unittest.mock import AsyncMock

import pytest
from expects import equal, expect

from src.auth.account.application.account_password_updater import AccountPasswordUpdater
from src.auth.account.infra.api.change_account_password_controller import ChangeAccountPasswordController


@pytest.mark.unit
class TestChangeAccountPasswordController:
    _response = None

    def setup_method(self) -> None:
        self._updater = AsyncMock(spec=AccountPasswordUpdater)
        self._controller = ChangeAccountPasswordController(self._updater)

    async def test_should_return_202_when_change_password_is_successful(self) -> None:
        self._updater.execute.return_value = None

        self._response = await self._controller.change_password(
            account_id="an-account-id", current_password="password!", new_password="new.password"
        )

        expect(self._response.status).to(equal(202))
        self._updater.execute.assert_awaited_once()
