from unittest.mock import ANY

import pytest
from pytest_mock import MockerFixture

from db import Post, PostCollection
from service import AdminLog, Poster, RequestRoot
from service.admin_log import AdminLogError
from service.poster import PosterError


@pytest.mark.asyncio
async def test_add_post(mocker: MockerFixture) -> None:
    post_collection = mocker.Mock(PostCollection)
    poster = mocker.Mock(Poster)
    admin_log = mocker.Mock(AdminLog)

    root = RequestRoot(post_collection, poster, admin_log)

    assert await root.add_post(1) is None  # type: ignore[func-returns-value]
    post_collection.merge.assert_called_once_with(Post(id=1, posted_id=None))


@pytest.mark.asyncio
async def test_post(mocker: MockerFixture) -> None:
    post_collection = mocker.Mock(PostCollection)
    poster = mocker.Mock(Poster)
    admin_log = mocker.Mock(AdminLog)

    root = RequestRoot(post_collection, poster, admin_log)

    post_collection.get_first_unposted.return_value = None
    assert not await root.post()

    post_collection.get_first_unposted.return_value = Post(id=1)
    poster.forward.return_value = 33
    assert await root.post()
    poster.forward.assert_called_once_with(1)
    post_collection.merge.assert_called_once_with(Post(id=1, posted_id=33))

    poster.forward.side_effect = PosterError
    assert not await root.post()
    admin_log.reply.assert_called_once_with(1, ANY)  # Error message is here

    admin_log.reply.side_effect = AdminLogError
    with pytest.raises(AdminLogError):
        await root.post()
