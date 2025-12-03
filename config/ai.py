from pydantic import Field

from config.base import BaseConfig


class AIBaseConfig(BaseConfig):
    API_KEY: str = Field(...)
    MODEL: str = Field("gpt-5.1")

    class Config:
        env_prefix = "AI_"
