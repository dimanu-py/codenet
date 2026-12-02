from typing import override

from src.auth.shared.domain.password_manager import PasswordManager


class FakePasswordManager(PasswordManager):
    @override
    def hash(self, plain_password: str) -> str:
        return f"hashed:{plain_password}"

    @override
    def verify_credentials(self, password: str, stored_password: str) -> bool:
        return password == stored_password
