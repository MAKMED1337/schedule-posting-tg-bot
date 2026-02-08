from pydantic import BaseModel

from .types import Identifier


class User(BaseModel):
    id: int
    username: str | None


def check_same(user: User | None, identifier: Identifier) -> bool:
    if user is None:
        return False
    return identifier in (user.username, user.id)  # Types should prevent crossreferencing


class Permissions:
    def __init__(self, admin: Identifier) -> None:
        self.admin = admin

    def can_post(self, user: User | None) -> bool:
        return check_same(user, self.admin)

    def can_add_post(self, user: User | None) -> bool:
        return check_same(user, self.admin)

    def can_config(self, user: User | None) -> bool:
        return check_same(user, self.admin)
