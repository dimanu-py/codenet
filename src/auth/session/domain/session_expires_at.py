from src.shared.domain.value_objects.datetime_utc import DatetimeUtc


class SessionExpiresAt(DatetimeUtc):
    def is_expired_at(self, other: DatetimeUtc) -> bool:
        return self < other
