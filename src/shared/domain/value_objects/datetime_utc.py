from datetime import datetime, timedelta

from value_object import ValueObject, validate

from src.shared.domain.exceptions.domain_error import DomainValidationError


class DatetimeUtc(ValueObject[datetime]):
    @validate
    def _ensure_has_value(self) -> None:
        if self._value is None:
            raise DomainValidationError(message="Value is required, can't be None")

    @validate
    def _ensure_is_datetime(self) -> None:
        if not isinstance(self._value, datetime):
            raise DomainValidationError(
                message=f"Value '{self._value}' is not of type {datetime.__name__}",
            )

    @validate
    def _ensure_has_utc_timezone(self) -> None:
        if self._value.tzinfo is None or self._value.tzinfo.utcoffset(self._value) != timedelta(0):
            raise DomainValidationError(
                message=f"Value '{self._value}' must have UTC timezone",
            )

    def __lt__(self, other: "DatetimeUtc") -> bool:
        return self._value < other._value
