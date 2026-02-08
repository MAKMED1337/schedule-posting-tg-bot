from typing import Any

from telegram import Bot, ReplyParameters
from telegram.error import TelegramError


class AdminLogError(BaseException):
    pass


class AdminLog:
    def __init__(self, admin_id: int, bot: Bot) -> None:
        self.admin_id = admin_id
        self.bot = bot

    async def __send(self, *args: Any, **kwargs: Any) -> int:  # noqa: ANN401
        try:
            msg = await self.bot.send_message(self.admin_id, *args, **kwargs)
            return msg.id
        except TelegramError as e:
            raise AdminLogError from e

    async def reply(self, message_id: int, text: str) -> int:
        return await self.__send(text, reply_parameters=ReplyParameters(message_id, self.admin_id))

    async def send_message(self, text: str) -> int:
        return await self.__send(text)
