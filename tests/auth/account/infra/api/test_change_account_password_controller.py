from unittest.mock import AsyncMock

import pytest
from expects import equal, expect

from src.auth.account.application.account_password_updater import (
    AccountNotFound,
    AccountPasswordUpdater,
    IncorrectPassword,
    NewPasswordMatchesCurrent,
)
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

    async def test_should_return_422_when_new_password_matches_current(self) -> None:
        self._updater.execute.side_effect = NewPasswordMatchesCurrent()

        self._response = await self._controller.change_password(
            account_id="an-account-id", current_password="password!", new_password="password!"
        )

        expect(self._response.status).to(equal(422))
        self._updater.execute.assert_awaited_once()

    async def test_should_return_422_when_current_password_is_incorrect(self) -> None:
        self._updater.execute.side_effect = IncorrectPassword()

        self._response = await self._controller.change_password(
            account_id="an-account-id", current_password="incorrect.password", new_password="new.password"
        )

        expect(self._response.status).to(equal(401))
        self._updater.execute.assert_awaited_once()

    async def test_should_return_404_when_account_does_not_exist(self) -> None:
        self._updater.execute.side_effect = AccountNotFound("an-account-id")

        self._response = await self._controller.change_password(
            account_id="an-account-id", current_password="password!", new_password="new.password"
        )

        expect(self._response.status).to(equal(404))
        self._updater.execute.assert_awaited_once()
