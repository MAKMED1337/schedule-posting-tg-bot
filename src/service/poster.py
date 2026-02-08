from telegram import Bot
from telegram.error import TelegramError

from .types import Identifier


class PosterError(BaseException):
    pass


def format_send_identifier(chat: Identifier) -> Identifier:
    if isinstance(chat, int):
        return chat
    return ('' if chat.startswith('@') else '@') + chat


class Poster:
    def __init__(self, admin_id: int, chat_id: Identifier, bot: Bot) -> None:
        self.bot = bot
        self.admin_id = admin_id
        self.chat_id = format_send_identifier(chat_id)

    async def forward(self, message_id: int) -> int:
        try:
            msg_id = await self.bot.copy_message(self.chat_id, self.admin_id, message_id)
            return msg_id.message_id
        except TelegramError as e:
            raise PosterError from e
