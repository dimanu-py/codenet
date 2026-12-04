from datetime import datetime

from src.auth.account.domain.account import AccountPrimitives
from src.auth.account.domain.account_password_changed import AccountPasswordChanged, AccountPasswordChangedAttributes


class AccountPasswordChangedMother:
    @staticmethod
    def from_account(account: AccountPrimitives, changed_at: datetime) -> AccountPasswordChanged:
        return AccountPasswordChanged(
            id=account["id"],
            occurred_at=changed_at,
            attributes=AccountPasswordChangedAttributes(account_id=account["id"]),
        )
