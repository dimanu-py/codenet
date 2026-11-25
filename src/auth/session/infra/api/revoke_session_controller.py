from src.auth.session.application.session_revoker import SessionRevoker
from src.shared.infra.api.success_response import AcceptedResponse, SuccessResponse


class RevokeSessionController:
    def __init__(self, use_case: SessionRevoker) -> None:
        self._revoker = use_case

    async def revoke(self, refresh_token: str) -> SuccessResponse:
        await self._revoker.execute(refresh_token)
        return AcceptedResponse()
