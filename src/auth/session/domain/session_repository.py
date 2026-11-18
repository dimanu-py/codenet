from abc import ABC, abstractmethod

from src.auth.session.domain.session import Session


class SessionRepository(ABC):
    @abstractmethod
    async def save(self, session: Session) -> None:
        raise NotImplementedError
