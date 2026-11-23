from unittest.mock import AsyncMock

import pytest
from expects import equal, expect

from src.auth.session.application.session_authenticator import SessionToken
from src.auth.session.application.session_refresher import (
    SessionAlreadyRotated,
    SessionExpired,
    SessionRefresher,
)
from src.auth.session.domain.session_not_found import SessionNotFound
from src.auth.session.infra.api.refresh_session_controller import RefreshSessionController


@pytest.mark.unit
@pytest.mark.asyncio
class TestRefreshSessionController:
    _response = None

    def setup_method(self) -> None:
        self._refresher = AsyncMock(spec=SessionRefresher)
        self._controller = RefreshSessionController(use_case=self._refresher)

    async def test_should_return_200_when_new_access_and_refresh_tokens_are_issued(self) -> None:
        token = self._should_generate_new_session_tokens()

        self._response = await self._controller.refresh(refresh_token="previous-refresh-token")

        self._assert_contract_is_met_on_success(token)

    async def test_should_return_401_when_the_refresh_token_has_expired(self) -> None:
        self._should_reject_expired_session()

        self._response = await self._controller.refresh(refresh_token="expired-refresh-token")

        self._assert_contract_is_met_on_error(401)

    async def test_should_return_401_when_the_refresh_token_was_already_rotated(self) -> None:
        self._should_reject_already_rotated_session()

        self._response = await self._controller.refresh(refresh_token="previous-refresh-token")

        self._assert_contract_is_met_on_error(401)

    async def test_should_return_404_when_refresh_token_was_never_issued(self) -> None:
        self._should_reject_session_not_issued()

        self._response = await self._controller.refresh(refresh_token="unknown-refresh-token")

        self._assert_contract_is_met_on_error(404)

    def _should_reject_session_not_issued(self) -> None:
        self._refresher.execute.side_effect = SessionNotFound

    def _should_generate_new_session_tokens(self) -> SessionToken:
        token = SessionToken(
            access_token="any",
            token_type="bearer",
            expires_in=3600,
            refresh_token="any",
        )
        self._refresher.execute.return_value = token
        return token

    def _assert_contract_is_met_on_success(self, token: SessionToken) -> None:
        expect(self._response.status).to(equal(200))
        expect(self._response.data).to(equal(token))

    def _should_reject_expired_session(self) -> None:
        self._refresher.execute.side_effect = SessionExpired

    def _assert_contract_is_met_on_error(self, expected_status_code: int) -> None:
        expect(self._response.status).to(equal(expected_status_code))

    def _should_reject_already_rotated_session(self) -> None:
        self._refresher.execute.side_effect = SessionAlreadyRotated
