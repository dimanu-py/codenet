from src.shared.infra.api.error_response import ErrorResponse
from src.shared.infra.api.success_response import SuccessResponse


class RefreshSessionController:
    async def refresh(self, refresh_token) -> SuccessResponse | ErrorResponse:
        raise NotImplementedError
