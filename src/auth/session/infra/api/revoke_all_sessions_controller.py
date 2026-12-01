from src.auth.session.application.all_sessions_revoker import AllSessionsRevoker
from src.shared.infra.api.error_response import ErrorResponse
from src.shared.infra.api.success_response import AcceptedResponse, SuccessResponse


class RevokeAllSessionsController:
    def __init__(self, use_case: AllSessionsRevoker) -> None:
        self._revoker = use_case

    async def revoke_all(self, account_id: str) -> SuccessResponse | ErrorResponse:
        await self._revoker.execute(account_id=account_id)
        return AcceptedResponse()
