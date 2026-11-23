from datetime import datetime, timedelta
from typing import Self, TypedDict

from value_object import AggregateRoot

from src.auth.session.domain.session_account_id import SessionAccountId
from src.auth.session.domain.session_created_at import SessionCreatedAt
from src.auth.session.domain.session_expires_at import SessionExpiresAt
from src.auth.session.domain.session_id import SessionId
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.session_revoked_at import SessionRevokedAt
from src.shared.domain.value_objects.datetime_utc import DatetimeUtc


class SessionPrimitives(TypedDict):
    id: str
    account_id: str
    refresh_token: str
    expires_at: datetime
    created_at: datetime
    revoked_at: datetime | None
    previous_session_id: str | None


class Session(AggregateRoot):
    _EXPIRATION_TTL_DAYS = 30

    def __init__(
        self,
        id: str,
        account_id: str,
        refresh_token: str,
        expires_at: datetime,
        created_at: datetime,
        revoked_at: datetime | None,
        previous_session_id: str | None,
    ) -> None:
        self._id = SessionId(id)
        self._account_id = SessionAccountId(account_id)
        self._refresh_token = SessionRefreshToken(refresh_token)
        self._expires_at = SessionExpiresAt(expires_at)
        self._created_at = SessionCreatedAt(created_at)
        self._revoked_at = SessionRevokedAt(revoked_at) if revoked_at else None
        self._previous_session_id = previous_session_id

    @classmethod
    def start(cls, session_id: str, account_id: str, refresh_token: str, created_at: datetime) -> Self:
        return cls(
            id=session_id,
            account_id=account_id,
            refresh_token=refresh_token,
            expires_at=created_at + timedelta(days=cls._EXPIRATION_TTL_DAYS),
            created_at=created_at,
            revoked_at=None,
            previous_session_id=None,
        )

    @classmethod
    def refresh(cls, previous_session: Self, session_id: str, refresh_token: str, created_at: datetime) -> Self:
        return cls(
            id=session_id,
            account_id=previous_session._account_id.value,
            refresh_token=refresh_token,
            created_at=created_at,
            expires_at=created_at + timedelta(days=cls._EXPIRATION_TTL_DAYS),
            revoked_at=None,
            previous_session_id=previous_session._id.value,
        )

    def is_expired(self, at: datetime) -> bool:
        return self._expires_at.is_expired_at(DatetimeUtc(at))

    def revoke(self, at: datetime) -> None:
        self._revoked_at = SessionRevokedAt(at)

    def is_revoked(self) -> bool:
        return False if self._revoked_at is None else True

    @property
    def refresh_token(self) -> SessionRefreshToken:
        return self._refresh_token

    @property
    def account_id(self) -> SessionAccountId:
        return self._account_id

    @property
    def id(self) -> SessionId:
        return self._id
