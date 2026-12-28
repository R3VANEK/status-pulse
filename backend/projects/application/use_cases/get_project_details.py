from dataclasses import dataclass
from uuid import UUID

from projects.application.interfaces import ProjectDetailsRepository
from projects.application.read_models import (
    ProjectDetailsAttachment,
    ProjectMember,
)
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
    name: str
    description: str | None
    status: str
    attachments: list[ProjectDetailsAttachment]
    members: list[ProjectMember]
    completed_tasks: int
    total_tasks: int


class UseCase(BaseUseCase):
    def __init__(
        self,
        projects: type[ProjectDetailsRepository],
    ) -> None:
        self._projects = projects

    def execute(self, command: Command) -> ResponseDTO:
        project = self._projects.get(
            actor_id=command.actor_id,
            project_id=command.project_id,
        )

        if project is None:
            raise ProjectNotFoundException()

        return ResponseDTO(
            name=project.name,
            description=project.description,
            status=project.status,
            attachments=project.attachments,
            members=project.members,
            completed_tasks=project.completed_tasks,
            total_tasks=project.total_tasks,
        )
