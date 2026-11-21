from datetime import UTC, datetime, timedelta


class DatetimeUtcPrimitivesMother:
    @staticmethod
    def dummy() -> datetime:
        return datetime(2026, 11, 7, 15, 30, 0, tzinfo=UTC)

    @classmethod
    def past(cls) -> datetime:
        return cls.dummy() - timedelta(days=1)

    @classmethod
    def future(cls) -> datetime:
        return cls.dummy() + timedelta(days=1)
