from pydantic_settings import BaseSettings, SettingsConfigDict


class DBSettings(BaseSettings):
    model_config = SettingsConfigDict(case_sensitive=False)

    db_url: str = 'sqlite+aiosqlite:///db.sqlite'  # this engine should be async


settings = DBSettings()  # pyright: ignore[reportCallIssue]
