from collections.abc import Collection
from dataclasses import dataclass
from uuid import UUID
from typing import Final
from datetime import datetime
from projects.domain.enums import ProjectStatus, TaskStatus
from projects.domain.exceptions import (
    InvalidProjectDeadlineException,
    IllegalProjectStateTransitionException,
    InvalidTaskDeadlineException,
    IllegalTaskStateTransitionException,
)
from shared.domain.entities import File
from shared.domain.enums import Role
from shared.domain.permissions import ProjectPermissions
from accounts.domain.entities import User
from projects.domain import exceptions

_PROJECT_STATUS_TRANSTITIONS: Final[dict[ProjectStatus, frozenset[ProjectStatus]]] = {
    ProjectStatus.PLANNED: frozenset([ProjectStatus.IN_PROGRESS]),
    ProjectStatus.IN_PROGRESS: frozenset([ProjectStatus.COMPLETED]),
    ProjectStatus.COMPLETED: frozenset([]),
}

_TASK_STATUS_TRANSTITIONS: Final[dict[TaskStatus, frozenset[TaskStatus]]] = {
    TaskStatus.PLANNED: frozenset([TaskStatus.IN_PROGRESS]),
    TaskStatus.IN_PROGRESS: frozenset([TaskStatus.COMPLETED]),
    TaskStatus.COMPLETED: frozenset([]),
}


@dataclass(frozen=True, slots=True)
class ProjectAttachment:
    id: UUID | None
    file: File
    upload_date: datetime


@dataclass(frozen=True, slots=True)
class Project:
    id: UUID | None
    name: str
    description: str | None
    attachments: list[ProjectAttachment]
    status: ProjectStatus
    deadline: datetime
    created_at: datetime

    def __post_init__(self) -> None:
        if self.deadline <= self.created_at:
            raise InvalidProjectDeadlineException(
                deadline=self.deadline, created_at=self.created_at
            )

    def _transition_to_status(self, desired_status: ProjectStatus) -> None:
        if desired_status not in _PROJECT_STATUS_TRANSTITIONS[self.status]:
            raise IllegalProjectStateTransitionException(
                current_status=self.status,
                desired_status=desired_status,
            )
        object.__setattr__(self, "status", desired_status)

    def complete(self) -> None:
        self._transition_to_status(desired_status=ProjectStatus.COMPLETED)

    def start(self) -> None:
        self._transition_to_status(desired_status=ProjectStatus.IN_PROGRESS)

    def add_attachment(self, attachment: ProjectAttachment) -> ProjectAttachment:
        """Adds and returns the new attachment."""

        if self.status == ProjectStatus.COMPLETED:
            raise exceptions.ClosedProjectException(action="adding attachment")

        self.attachments.append(attachment)
        return attachment

    def get_attachment(self, id: UUID) -> ProjectAttachment:
        """Returns the attachment with the given id."""

        attachment = next((obj for obj in self.attachments if obj.id == id), None)

        if attachment is None:
            raise exceptions.ProjectAttachmentNotFoundException

        return attachment

    def delete_attachment(self, id: UUID) -> ProjectAttachment:
        "Removes and returns deleted attachment."

        if self.status == ProjectStatus.COMPLETED:
            raise exceptions.ClosedProjectException(action="deleting attachment")

        deleted_attachment = self.get_attachment(id=id)
        self.attachments.remove(deleted_attachment)

        return deleted_attachment


@dataclass(frozen=True, slots=True)
class Task:
    id: UUID | None
    name: str
    description: str | None
    status: TaskStatus
    deadline: datetime
    assigned_to: User | None
    created_by: User | None
    created_at: datetime

    def __post_init__(self) -> None:
        if self.deadline <= self.created_at:
            raise InvalidTaskDeadlineException(
                deadline=self.deadline, created_at=self.created_at
            )

    def _transition_to_status(self, desired_status: TaskStatus) -> None:
        if desired_status not in _TASK_STATUS_TRANSTITIONS[self.status]:
            raise IllegalTaskStateTransitionException(
                current_status=self.status,
                desired_status=desired_status,
            )
        object.__setattr__(self, "status", desired_status)

    def complete(self) -> None:
        self._transition_to_status(desired_status=TaskStatus.COMPLETED)

    def start(self) -> None:
        self._transition_to_status(desired_status=TaskStatus.IN_PROGRESS)


@dataclass(frozen=True, slots=True)
class ProjectMembershipInvite:
    id: UUID | None
    project_id: UUID
    invited_user_id: UUID
    email: str
    role: Role
    created_by_id: UUID
    created_at: datetime
    expires_at: datetime

    @staticmethod
    def ensure_actor_can_invite(
        actor_permissions: Collection[ProjectPermissions],
    ) -> None:
        """Domain-level guard mirroring the presentation authorization check."""

        if ProjectPermissions.ADD_MEMBER not in actor_permissions:
            raise exceptions.MissingProjectPermissionException(
                ProjectPermissions.ADD_MEMBER
            )

    def ensure_can_be_accepted(self, *, now: datetime) -> None:
        """Reject invitations that have already expired."""

        if self.expires_at <= now:
            raise exceptions.ProjectInviteNotFoundException()

    @classmethod
    def create(
        cls,
        *,
        project: Project,
        actor_id: UUID,
        actor_permissions: Collection[ProjectPermissions],
        invited_user_id: UUID,
        email: str,
        role: Role,
        now: datetime,
        expires_at: datetime,
    ) -> "ProjectMembershipInvite":
        """Build a new invitation after applying the invitation business rules."""

        cls.ensure_actor_can_invite(actor_permissions=actor_permissions)

        if project.id is None:
            raise ValueError("Cannot invite to a project without an id.")

        if project.status == ProjectStatus.COMPLETED:
            raise exceptions.ClosedProjectException(action="inviting a member")

        if actor_id == invited_user_id:
            raise exceptions.SelfProjectInviteException()

        if expires_at <= now:
            raise exceptions.InvalidProjectInviteExpirationException()

        return cls(
            id=None,
            project_id=project.id,
            invited_user_id=invited_user_id,
            email=email,
            role=role,
            created_by_id=actor_id,
            created_at=now,
            expires_at=expires_at,
        )
