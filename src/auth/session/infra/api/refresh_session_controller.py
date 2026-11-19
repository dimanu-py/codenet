from src.auth.session.application.session_refresher import SessionRefresher
from src.shared.infra.api.error_response import ErrorResponse, UnauthorizedError
from src.shared.infra.api.success_response import SuccessResponse


class RefreshSessionController:
    def __init__(self, use_case: SessionRefresher) -> None:
        self._refresher = use_case

    async def refresh(self, refresh_token: str) -> SuccessResponse | ErrorResponse:
        return UnauthorizedError()
