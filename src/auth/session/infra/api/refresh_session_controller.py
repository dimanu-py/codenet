from src.auth.session.application.session_refresher import (
    SessionAlreadyRotated,
    SessionExpired,
    SessionRefresher,
)
from src.auth.session.domain.session_not_found import SessionNotFound
from src.shared.infra.api.error_response import ErrorResponse, UnauthorizedError
from src.shared.infra.api.success_response import OkResponse, SuccessResponse


class RefreshSessionController:
    def __init__(self, use_case: SessionRefresher) -> None:
        self._refresher = use_case

    async def refresh(self, refresh_token: str) -> SuccessResponse | ErrorResponse:
        try:
            token = await self._refresher.execute(refresh_token)
        except (SessionExpired, SessionAlreadyRotated, SessionNotFound) as error:
            return UnauthorizedError(error=error.to_primitives())
        return OkResponse(data=token)
