from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID

from projects.application.interfaces import ProjectRepository, TaskRepository
from projects.domain.entities import Task
from projects.domain.enums import TaskStatus
from projects.domain.exceptions import ProjectNotFoundException
from shared.application.use_cases.base import UseCase as BaseUseCase
from shared.presentation.pagination.offset_limit import (
    Command as OffsetLimitCommand,
    ResponseDTO as OffsetLimitResponseDTO,
)


@dataclass(frozen=True, slots=True)
class Command(OffsetLimitCommand):
    actor_id: UUID
    project_id: UUID
    statuses: Collection[TaskStatus] | None = None
    search: str | None = None


@dataclass(frozen=True, slots=True)
class ResponseDTO(OffsetLimitResponseDTO[Task]):
    pass


class UseCase(BaseUseCase):
    def __init__(
        self,
        projects: type[ProjectRepository],
        tasks: type[TaskRepository],
    ) -> None:
        self._projects = projects
        self._tasks = tasks

    def execute(self, command: Command) -> ResponseDTO:
        project = self._projects.get(
            actor_id=command.actor_id,
            project_id=command.project_id,
        )
        if project is None:
            raise ProjectNotFoundException()

        statuses = (
            [TaskStatus(status) for status in command.statuses]
            if command.statuses
            else None
        )

        tasks, total_count = self._tasks.list(
            actor_id=command.actor_id,
            project_id=command.project_id,
            statuses=statuses,
            search=command.search,
            offset=command.offset,
            limit=command.limit,
        )

        return ResponseDTO(
            offset=command.offset,
            limit=command.limit,
            total_count=total_count,
            data=tasks,
        )
