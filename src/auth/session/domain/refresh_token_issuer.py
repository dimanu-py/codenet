from abc import ABC, abstractmethod


class RefreshTokenIssuer(ABC):
    @abstractmethod
    def generate(self) -> str:
        raise NotImplementedError
