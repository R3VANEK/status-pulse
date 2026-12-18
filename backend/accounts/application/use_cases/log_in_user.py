from dataclasses import dataclass

from accounts.application.interfaces import TokenPair, TokenService, UserRepository
from accounts.domain.exceptions import InvalidCredentialsException
from shared.application.use_cases.base import (
    Command as BaseCommand,
    UseCase as BaseUseCase,
)


@dataclass(frozen=True, slots=True)
class Command(BaseCommand):
    identifier: str
    password: str


class LoginUserUseCase(BaseUseCase):
    def __init__(self, users: UserRepository, tokens: TokenService) -> None:
        self._users = users
        self._tokens = tokens

    def execute(self, command: Command) -> TokenPair:
        user = self._users.get_by_credentials(command.identifier, command.password)

        if user is None or not user.is_active:
            raise InvalidCredentialsException()

        return self._tokens.issue_for(user)
