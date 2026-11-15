from abc import ABC, abstractmethod


class RefreshTokenIssuer(ABC):
    @abstractmethod
    def generate(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def hash(self, plain_token: str) -> str:
        raise NotImplementedError
