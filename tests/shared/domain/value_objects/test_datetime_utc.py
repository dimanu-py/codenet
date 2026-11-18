from datetime import UTC, datetime

from expects import equal, expect, raise_error

from src.shared.domain.exceptions.domain_error import DomainValidationError
from src.shared.domain.value_objects.datetime_utc import DatetimeUtc


class TestDatetimeUtc:
    def test_should_create_as_datetime_with_utc_timezone(self) -> None:
        value = datetime(2020, 1, 1, tzinfo=UTC)

        created_at = DatetimeUtc(value)

        expect(created_at.value).to(equal(value))

    def test_should_raise_error_if_value_is_empty(self) -> None:
        empty_value = None

        expect(lambda: DatetimeUtc(empty_value)).to(raise_error(DomainValidationError))

    def test_should_raise_error_if_value_is_not_datetime(self) -> None:
        not_datetime_value = "2020-01-01T00:00:00Z"

        expect(lambda: DatetimeUtc(not_datetime_value)).to(raise_error(DomainValidationError))

    def test_should_raise_error_if_value_does_not_have_utc_timezone(self) -> None:
        value_without_utc_timezone = datetime(2020, 1, 1)

        expect(lambda: DatetimeUtc(value_without_utc_timezone)).to(raise_error(DomainValidationError))
