from pydantic import BaseModel, Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class OpenAPIServer(BaseModel):
    url: str
    description: str | None = None


class Settings(BaseSettings):
    app_name: str = "py-api"
    app_version: str = "0.1.0"
    environment: str = "local"
    debug: bool = True
    log_level: str = "INFO"
    app_host: str = "127.0.0.1"
    app_port: int = 8080
    api_v1_prefix: str = "/api/v1"
    database_url: str = "mysql+pymysql://app:app@127.0.0.1:3306/app?charset=utf8mb4"
    database_echo: bool = False
    database_pool_pre_ping: bool = True
    database_pool_recycle: int = 3600
    enable_docs: bool = True
    check_database_on_startup: bool = False
    openapi_servers: list[OpenAPIServer] = Field(
        default_factory=lambda: [
            OpenAPIServer(url="http://127.0.0.1:8080", description="local"),
        ]
    )

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=False,
        extra="ignore",
    )

    @computed_field
    @property
    def docs_url(self) -> str | None:
        return "/docs" if self.enable_docs else None

    @computed_field
    @property
    def redoc_url(self) -> str | None:
        return "/redoc" if self.enable_docs else None


settings = Settings()
