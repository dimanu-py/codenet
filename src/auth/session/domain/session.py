from datetime import datetime, timedelta
from typing import Self, TypedDict

from value_object import AggregateRoot


class SessionPrimitives(TypedDict):
    id: str
    account_id: str
    refresh_token: str
    expires_at: datetime
    created_at: datetime


class Session(AggregateRoot):
    _EXPIRATION_TTL_DAYS = 30

    def __init__(
        self, id: str, account_id: str, refresh_token: str, expires_at: datetime, created_at: datetime
    ) -> None:
        self._id = id
        self._account_id = account_id
        self._refresh_token = refresh_token
        self._expires_at = expires_at
        self._created_at = created_at

    @classmethod
    def start(cls, session_id: str, account_id: str, refresh_token: str, created_at: datetime) -> Self:
        return cls(
            id=session_id,
            account_id=account_id,
            refresh_token=refresh_token,
            expires_at=created_at + timedelta(days=cls._EXPIRATION_TTL_DAYS),
            created_at=created_at,
        )
