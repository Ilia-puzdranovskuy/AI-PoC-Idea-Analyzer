from pydantic import Field

from config.base import BaseConfig


class AppBaseConfig(BaseConfig):
    APP_TITLE: str = Field(default="Python")
    PORT: str = Field(default="8000")
    HOST: str = Field(default="localhost")
    RELOAD: bool = Field(default=False)
    ALLOWED_ORIGINS: str = Field(default="*")
