from dataclasses import dataclass
from uuid import UUID

from projects.application.interfaces import ProjectRepository
from projects.domain.exceptions import ProjectNotFoundException
from shared.application.use_cases.base import (
    Command as BaseCommand,
    ResponseDTO as BaseResponseDTO,
    UseCase as BaseUseCase,
)


@dataclass(frozen=True, slots=True)
class Command(BaseCommand):
    actor_id: UUID
    project_id: UUID


@dataclass(frozen=True, slots=True)
class ResponseDTO(BaseResponseDTO):
    objects_deleted_count: int


class UseCase(BaseUseCase):
    def __init__(
        self,
        projects: type[ProjectRepository],
    ) -> None:
        self._projects = projects

    def execute(self, command: Command) -> ResponseDTO:
        objects_deleted_count = self._projects.delete(
            actor_id=command.actor_id,
            project_id=command.project_id,
        )

        if objects_deleted_count == 0:
            raise ProjectNotFoundException()

        return ResponseDTO(objects_deleted_count=objects_deleted_count)
