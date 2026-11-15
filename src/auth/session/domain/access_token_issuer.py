from abc import ABC, abstractmethod


class AccessTokenIssuer(ABC):
    @abstractmethod
    async def generate_token(self, account_id: str) -> dict:
        raise NotImplementedError
