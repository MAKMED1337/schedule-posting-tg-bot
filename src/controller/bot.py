import logging
from collections.abc import Awaitable, Callable, Coroutine
from functools import wraps
from typing import Any, Concatenate, cast

from sqlalchemy.ext.asyncio import AsyncSession
from telegram import Bot, Message, Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from db import PostCollection, UsernameCacheCollection, get_db
from db import start as start_db
from db import stop as stop_db
from db.username_cache import UsernameCache
from service import AdminLog, Permissions, Poster, RequestRoot, User
from settings import bot_settings, forward_settings

logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logging.getLogger('httpx').setLevel(logging.WARNING)

logger = logging.getLogger(__name__)


def require[T](obj: T | None) -> T:
    return cast('T', obj)


def inject_db[**P, Ret](func: Callable[Concatenate[P], Awaitable[Ret]]) -> Callable[..., Coroutine[Any, Any, Ret]]:
    @wraps(func)
    async def decorator(*args: P.args, **kwargs: P.kwargs) -> Ret:
        async with get_db() as db:
            return await func(*args, **kwargs, db=db)  # type: ignore[arg-type]

    return decorator


def update_cache[**P, Ret](
    func: Callable[Concatenate[Update, P], Awaitable[Ret]],
) -> Callable[..., Coroutine[Any, Any, Any]]:
    @wraps(func)
    async def decorator(update: Update, *args: P.args, **kwargs: P.kwargs) -> Ret:
        if (message := update.message) and (user := message.from_user) and user.username:
            db = cast('AsyncSession', kwargs['db'])
            username_cache_collection = UsernameCacheCollection(db)
            message = require(update.message)
            await username_cache_collection.merge(UsernameCache(username=user.username, id=user.id))

        return await func(update, *args, **kwargs)

    return decorator


async def require_admin_id(username_cache_collection: UsernameCacheCollection) -> int:
    admin = forward_settings.admin

    if isinstance(admin, int):
        return admin
    admin_id = await username_cache_collection.get_id(admin)
    if admin_id is None:
        raise AssertionError  # Admin id should exist during this method
    return admin_id


def get_permissions() -> Permissions:
    return Permissions(forward_settings.admin)


async def get_request_root(bot: Bot, db: AsyncSession) -> RequestRoot:
    username_cache = UsernameCacheCollection(db)
    admin_id = await require_admin_id(username_cache)

    post_collection = PostCollection(db)

    poster = Poster(admin_id, forward_settings.channel, bot)
    admin_log = AdminLog(admin_id, bot)
    return RequestRoot(forward_settings.admin, forward_settings.channel, post_collection, poster, admin_log)


def get_permissions_user(message: Message) -> User | None:
    user = message.from_user
    return None if user is None else User.model_validate(user, from_attributes=True)


@inject_db
@update_cache
async def on_post(update: Update, _: ContextTypes.DEFAULT_TYPE, db: AsyncSession) -> None:
    message = require(update.message)
    permissions = get_permissions()

    if not permissions.can_post(get_permissions_user(message)):
        await message.reply_text('Only admin can access it')
        return

    logger.info('Post requested')
    request_root = await get_request_root(update.get_bot(), db)
    await request_root.do_post()


@inject_db
@update_cache
async def on_message(update: Update, _: ContextTypes.DEFAULT_TYPE, db: AsyncSession) -> None:
    message = require(update.message)
    permissions = get_permissions()

    if not permissions.can_post(get_permissions_user(message)):
        await message.reply_text('Only admin can access it')
        return

    logger.info('New message')
    request_root = await get_request_root(update.get_bot(), db)
    await request_root.add_post(message.id)


async def start(*_: object) -> None:
    await start_db()


async def stop(*_: object) -> None:
    await stop_db()


def main() -> None:
    application = Application.builder().token(bot_settings.token).post_init(start).post_shutdown(stop).build()

    application.add_handler(CommandHandler('post', on_post))
    application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, on_message))

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
