from src.shared.infra.api.success_response import SuccessResponse


class RevokeSessionController:
    async def revoke(self, refresh_token: str) -> SuccessResponse:
        raise NotImplementedError
