from dataclasses import dataclass

from shared.application.use_cases.base import (
    Command as BaseCommand,
    ResponseDTO as BaseResponseDTO,
    UseCase as BaseUseCase,
)
from shared.domain.enums import Role
from projects.presentation.emails import invite_member


@dataclass(frozen=True, slots=True)
class Command(BaseCommand):
    email: str
    role: Role


@dataclass(frozen=True, slots=True)
class ResponseDTO(BaseResponseDTO):
    created: bool


class UseCase(BaseUseCase):
    def __init__(
        self,
    ) -> None: ...

    def execute(self, command: Command) -> ResponseDTO:

        invite_member.Email(
            project_name="Abrakdabra",
            invitation_url="http://localhost:3000",
        ).send(recipients=["foo@example.com"])

        return ResponseDTO(created=True)
