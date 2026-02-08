from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=False)

    token: str


settings = BotSettings()  # pyright: ignore[reportCallIssue]
