from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from projects.application.interfaces import ProjectRepository
from projects.domain.entities import Project
from projects.domain.enums import ProjectStatus
from shared.application.use_cases.base import (
    Command as BaseCommand,
    ResponseDTO as BaseResponseDTO,
    UseCase as BaseUseCase,
)


@dataclass(frozen=True, slots=True)
class Command(BaseCommand):
    name: str
    description: str | None
    deadline: datetime
    status: ProjectStatus = ProjectStatus.PLANNED


@dataclass(frozen=True, slots=True)
class ResponseDTO(BaseResponseDTO):
    id: UUID
    name: str
    description: str | None
    status: ProjectStatus
    created_at: datetime
    deadline: datetime


class UseCase(BaseUseCase):
    def __init__(
        self,
        projects: type[ProjectRepository],
    ) -> None:
        self._projects = projects

    def execute(self, command: Command) -> ResponseDTO:
        project = Project(
            id=None,
            name=command.name,
            description=command.description,
            attachments=[],
            status=command.status,
            created_at=datetime.now(timezone.utc),
            deadline=command.deadline,
        )

        saved_project = self._projects.create(project=project)

        if saved_project.id is None:
            raise RuntimeError("The saved project has no ID.")

        return ResponseDTO(
            id=saved_project.id,
            name=saved_project.name,
            description=saved_project.description,
            status=saved_project.status,
            created_at=saved_project.created_at,
            deadline=saved_project.deadline,
        )
