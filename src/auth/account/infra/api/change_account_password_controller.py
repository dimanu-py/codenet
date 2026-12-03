from src.auth.account.application.account_password_updater import (
    AccountNotFound,
    AccountPasswordUpdater,
    IncorrectPassword,
    NewPasswordMatchesCurrent,
)
from src.shared.infra.api.error_response import (
    ErrorResponse,
    ResourceNotFoundError,
    UnauthorizedError,
    UnprocessableEntityError,
)
from src.shared.infra.api.success_response import AcceptedResponse, SuccessResponse


class ChangeAccountPasswordController:
    def __init__(self, use_case: AccountPasswordUpdater) -> None:
        self._updater = use_case

    async def change_password(
        self, account_id: str, current_password: str, new_password: str
    ) -> SuccessResponse | ErrorResponse:
        try:
            await self._updater.execute(
                account_id=account_id, current_password=current_password, new_password=new_password
            )
        except NewPasswordMatchesCurrent as error:
            return UnprocessableEntityError(error=error.to_primitives())
        except IncorrectPassword as error:
            return UnauthorizedError(error=error.to_primitives())
        except AccountNotFound as error:
            return ResourceNotFoundError(error=error.to_primitives())
        return AcceptedResponse()
