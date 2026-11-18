from typing import override
from unittest.mock import Mock

from src.shared.domain.uuid_generator import UuidGenerator


class MockUuidGenerator(UuidGenerator):
    def __init__(self) -> None:
        self._mock_uuid_generator = Mock()

    @override
    def random(self) -> str:
        self._mock_uuid_generator.assert_called()
        return self._mock_uuid_generator.return_value

    def should_generate(self, identifier: str) -> None:
        self._mock_uuid_generator()
        self._mock_uuid_generator.return_value = identifier
