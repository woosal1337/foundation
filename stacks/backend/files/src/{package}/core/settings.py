from functools import lru_cache
from typing import Literal, Self

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

PRODUCTION_SHORTCUT = "Remove DEV_SHORTCUTS: production allows no development shortcut."


class Settings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=True)

    app_env: Literal["development", "production"] = Field(
        default="production", validation_alias="APP_ENV"
    )
    dev_shortcuts: Literal["true", "false"] | None = Field(
        default=None, validation_alias="DEV_SHORTCUTS"
    )

    @model_validator(mode="after")
    def refuse_shortcuts_in_production(self) -> Self:
        if self.app_env == "production" and self.dev_shortcuts is not None:
            raise ValueError(PRODUCTION_SHORTCUT)
        return self

    @property
    def shortcuts(self) -> bool:
        return self.app_env == "development" and self.dev_shortcuts != "false"


@lru_cache
def get_settings() -> Settings:
    return Settings()
