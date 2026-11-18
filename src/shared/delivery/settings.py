from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class DatabaseSettings(BaseModel):
    user: str = "postgres"
    password: str = "postgres"
    db: str = "postgres"
    host: str = "localhost"
    port: str = "5432"

    @property
    def url(self) -> str:
        return f"postgresql+asyncpg://{self.user}:{self.password}@{self.host}:{self.port}/{self.db}"


class JwtSettings(BaseModel):
    secret_key: str = "default-secret-key-longer-than-32-characters"
    algorithm: str = "HS256"
    expires_in: int = Field(default=3600, gt=0)


class RefreshTokenSettings(BaseModel):
    server_key: str = "defaultserverkeylongerthan32characters"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=(".env", ".env.prod"), env_nested_delimiter="__", extra="ignore")

    database: DatabaseSettings = Field(default_factory=DatabaseSettings)
    jwt: JwtSettings
    refresh_token: RefreshTokenSettings
