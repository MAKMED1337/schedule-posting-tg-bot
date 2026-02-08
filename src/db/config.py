from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlmodel import SQLModel

from settings import db_settings

engine = create_async_engine(db_settings.db_url)
make_session = async_sessionmaker(engine, expire_on_commit=False)


async def start() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(SQLModel.metadata.create_all)


async def stop() -> None:
    await engine.dispose()


@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession]:
    session = make_session()
    try:
        yield session
        await session.commit()
    except:
        await session.rollback()
        raise
    finally:
        await session.close()
