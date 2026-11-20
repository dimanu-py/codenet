from src.auth.session.application.session_refresher import RefreshTokenExpired, RefreshTokenNotFound, SessionRefresher
from src.shared.infra.api.error_response import ErrorResponse, UnauthorizedError
from src.shared.infra.api.success_response import OkResponse, SuccessResponse


class RefreshSessionController:
    def __init__(self, use_case: SessionRefresher) -> None:
        self._refresher = use_case

    async def refresh(self, refresh_token: str) -> SuccessResponse | ErrorResponse:
        try:
            new_refresh_token = await self._refresher.execute(refresh_token)
        except (RefreshTokenNotFound, RefreshTokenExpired) as error:
            return UnauthorizedError(error=error.to_primitives())
        return OkResponse(data=new_refresh_token)
