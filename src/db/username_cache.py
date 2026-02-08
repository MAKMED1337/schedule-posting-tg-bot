from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import Field, SQLModel, select


class UsernameCache(SQLModel, table=True):
    username: str = Field(primary_key=True)
    id: int


class UsernameCacheCollection:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_id(self, username: str) -> int | None:
        stmt = select(UsernameCache.id).where(UsernameCache.username == username)
        return await self.db.scalar(stmt)  # type: ignore[no-any-return]

    async def merge(self, username_cache: UsernameCache) -> None:
        await self.db.merge(username_cache)
