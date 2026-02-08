from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import Field, SQLModel, select


class Post(SQLModel, table=True):
    id: int = Field(primary_key=True)
    posted_id: int | None = None


class PostCollection:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_first_unposted(self) -> Post | None:
        stmt = select(Post).where(Post.posted_id == None).limit(1)  # noqa: E711, `is None` is not supported by sqlalchemy
        return await self.db.scalar(stmt)  # type: ignore[no-any-return]

    async def merge(self, post: Post) -> None:
        await self.db.merge(post)
