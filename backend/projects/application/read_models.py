from dataclasses import dataclass
from uuid import UUID


@dataclass(frozen=True, slots=True)
class ProjectDetailsAttachment:
    id: UUID
    name: str
    size: int


@dataclass(frozen=True, slots=True)
class ProjectMember:
    first_name: str
    last_name: str


@dataclass(frozen=True, slots=True)
class ProjectDetails:
    name: str
    description: str | None
    status: str
    attachments: list[ProjectDetailsAttachment]
    members: list[ProjectMember]
    completed_tasks: int
    total_tasks: int
