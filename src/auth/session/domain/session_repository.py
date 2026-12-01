from abc import ABC, abstractmethod

from src.auth.session.domain.session import Session
from src.auth.session.domain.session_refresh_token import SessionRefreshToken
from src.auth.session.domain.sessions import Sessions
from src.shared.domain.criteria.criteria import Criteria
from src.shared.domain.value_objects.optional import Optional


class SessionRepository(ABC):
    @abstractmethod
    async def save(self, session: Session) -> None:
        raise NotImplementedError

    @abstractmethod
    async def update(self, session: Session) -> None:
        raise NotImplementedError

    @abstractmethod
    async def search(self, refresh_token: SessionRefreshToken) -> Optional[Session]:
        raise NotImplementedError

    @abstractmethod
    async def matching(self, criteria: Criteria) -> Sessions:
        raise NotImplementedError
