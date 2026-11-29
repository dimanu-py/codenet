from abc import ABC, abstractmethod


class TokenVerifier(ABC):
    @abstractmethod
    def verify(self, token: str) -> dict:
        raise NotImplementedError
