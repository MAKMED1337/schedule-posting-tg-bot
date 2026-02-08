import pytest

from service import Permissions, User


@pytest.mark.parametrize(
    ('user', 'result'), [(None, False), (User(id=1, username=None), False), (User(id=1337, username='leet'), True)]
)
def test_can_post(user: User, result: bool) -> None:  # noqa: FBT001
    permissions = Permissions(1337)
    assert permissions.can_post(user) == result
    permissions = Permissions('leet')
    assert permissions.can_post(user) == result


@pytest.mark.parametrize(
    ('user', 'result'), [(None, False), (User(id=1, username=None), False), (User(id=1337, username='leet'), True)]
)
def test_can_add_post(user: User, result: bool) -> None:  # noqa: FBT001
    permissions = Permissions(1337)
    assert permissions.can_add_post(user) == result
    permissions = Permissions('leet')
    assert permissions.can_add_post(user) == result


@pytest.mark.parametrize(
    ('user', 'result'), [(None, False), (User(id=1, username=None), False), (User(id=1337, username='leet'), True)]
)
def test_can_config(user: User, result: bool) -> None:  # noqa: FBT001
    permissions = Permissions(1337)
    assert permissions.can_config(user) == result
    permissions = Permissions('leet')
    assert permissions.can_config(user) == result
