from pydantic_settings import BaseSettings, SettingsConfigDict


class ForwardSettings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=False)

    admin: str | int
    channel: str | int


settings = ForwardSettings()  # pyright: ignore[reportCallIssue]
