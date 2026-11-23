from object_mother import StringUuidPrimitivesMother

from src.auth.session.domain.session import SessionPrimitives
from tests.auth.session.domain.mothers.session_id_primitives_mother import SessionIdPrimitivesMother
from tests.shared.domain.mothers.datetime_utc_primitives_mother import DatetimeUtcPrimitivesMother


class SessionPrimitivesMother:
    @staticmethod
    def dummy() -> SessionPrimitives:
        return SessionPrimitives(
            id=SessionIdPrimitivesMother.any(),
            account_id=StringUuidPrimitivesMother.any(),
            refresh_token="a_refresh_token",
            created_at=DatetimeUtcPrimitivesMother.dummy(),
            expires_at=DatetimeUtcPrimitivesMother.dummy(),
            revoked_at=None,
            previous_session_id=None,
        )

    @staticmethod
    def expired() -> SessionPrimitives:
        return SessionPrimitives(
            id=SessionIdPrimitivesMother.any(),
            account_id=StringUuidPrimitivesMother.any(),
            refresh_token="an_expired_refresh_token",
            created_at=DatetimeUtcPrimitivesMother.dummy(),
            expires_at=DatetimeUtcPrimitivesMother.past(),
            revoked_at=None,
            previous_session_id=None,
        )

    @staticmethod
    def active() -> SessionPrimitives:
        return SessionPrimitives(
            id=SessionIdPrimitivesMother.any(),
            account_id=StringUuidPrimitivesMother.any(),
            refresh_token="an_active_refresh_token",
            created_at=DatetimeUtcPrimitivesMother.dummy(),
            expires_at=DatetimeUtcPrimitivesMother.future(),
            revoked_at=None,
            previous_session_id=None,
        )

    @staticmethod
    def revoked() -> SessionPrimitives:
        return SessionPrimitives(
            id=SessionIdPrimitivesMother.any(),
            account_id=StringUuidPrimitivesMother.any(),
            refresh_token="a_revoked_token",
            created_at=DatetimeUtcPrimitivesMother.dummy(),
            expires_at=DatetimeUtcPrimitivesMother.future(),
            revoked_at=DatetimeUtcPrimitivesMother.dummy(),
            previous_session_id=None,
        )
