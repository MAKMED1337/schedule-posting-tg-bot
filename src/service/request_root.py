import logging

from db import Post, PostCollection

from .admin_log import AdminLog
from .poster import Poster, PosterError

logger = logging.getLogger(__name__)


class RequestRoot:
    def __init__(
        self,
        admin: str | int,
        channel: str | int,
        post_collection: PostCollection,
        poster: Poster,
        admin_log: AdminLog,
    ) -> None:
        self.post_collection = post_collection

        self.admin = admin
        self.channel = channel

        self.poster = poster
        self.admin_log = admin_log

    async def do_post(self) -> None:
        post = await self.post_collection.get_first_unposted()
        if post is None:
            logger.info('No posts left')
            return

        try:
            msg_id = await self.poster.forward(post.id)
            post.posted_id = msg_id
        except PosterError:
            logger.exception('Cannot post %s', post.id)
            await self.admin_log.reply(post.id, 'Error occured while posting this post')
            post.posted_id = -1

        await self.post_collection.merge(post)

    async def add_post(self, message_id: int) -> None:
        await self.post_collection.merge(Post(id=message_id))
