from typing import override

from src.auth.account.domain.account_password_changed import AccountPasswordChanged
from src.auth.session.application.all_sessions_revoker import AllSessionsRevoker
from src.shared.domain.event_bus.domain_event_subscriber import DomainEventSubscriber


class RevokeAllSessionsOnAccountPasswordChanged(DomainEventSubscriber[AccountPasswordChanged]):
    name = "revoke_all_sessions_on_account_password_changed"

    def __init__(self, use_case: AllSessionsRevoker) -> None:
        self._revoker = use_case

    @override
    async def on(self, event: AccountPasswordChanged) -> None:
        await self._revoker.execute(account_id=event.attributes["account_id"])

    @override
    def subscribed_to(self) -> type[AccountPasswordChanged]:
        return AccountPasswordChanged
