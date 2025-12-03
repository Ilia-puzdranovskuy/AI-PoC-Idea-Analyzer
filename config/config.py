from config.base import BaseConfig
from config.app import AppBaseConfig
from config.ai import AIBaseConfig

__all__ = ["settings", "Settings"]


class Settings(BaseConfig):
    app: AppBaseConfig = AppBaseConfig()
    ai: AIBaseConfig = AIBaseConfig()


settings = Settings()
