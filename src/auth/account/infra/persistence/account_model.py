from datetime import datetime
from typing import Self

from sqlalchemy import UUID, DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from src.auth.account.domain.account import Account
from src.shared.infra.persistence.sqlalchemy.base import Base


class AccountModel(Base):
    __tablename__ = "accounts"

    id: Mapped[str] = mapped_column(UUID(as_uuid=False), primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True)
    email: Mapped[str] = mapped_column(String, unique=True)
    password: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))

    @classmethod
    def from_domain(cls, account: Account) -> Self:
        return cls(**account.to_primitives())

    def update_from_domain(self, account: Account) -> None:
        primitives = account.to_primitives()
        self.username = primitives["username"]
        self.email = primitives["email"]
        self.password = primitives["password"]
        self.status = primitives["status"]
        self.created_at = primitives["created_at"]

    def to_domain(self) -> Account:
        return Account(
            id=self.id,
            username=self.username,
            email=self.email,
            password=self.password,
            status=self.status,
            created_at=self.created_at,
        )
