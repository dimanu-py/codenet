from datetime import datetime

from value_object import List

from src.auth.session.domain.session import Session


class Sessions(List[Session]):
    def __init__(self, sessions: list[Session]) -> None:
        super().__init__(sessions)

    def revoke(self, at: datetime) -> None:
        for session in self._value:
            session.revoke(at=at)

    def __getitem__(self, key: int) -> Session:
        return self._value[key]
