from abc import ABC, abstractmethod
from collections.abc import Collection
from uuid import UUID
from projects.application.read_models import ProjectDetails
from projects.domain.entities import (
    ProjectAttachment,
    Project,
    ProjectMembershipInvite,
    Task,
)
from projects.domain.enums import TaskStatus
from shared.domain.entities import File
from shared.domain.enums import Role
from shared.domain.permissions import ProjectPermissions
from typing import Any
from shared.infrastructure.repositories import RepositoryExceptionWrapper


class ProjectAttachmentRepository(ABC, metaclass=RepositoryExceptionWrapper):
    @staticmethod
    @abstractmethod
    def get(
        actor_id: UUID, project_id: UUID, attachment_id: UUID
    ) -> ProjectAttachment | None:
        """get attachment by project id and its id within actor scope"""

    @staticmethod
    @abstractmethod
    def delete(actor_id: UUID, project_id: UUID, attachment_id: UUID) -> int:
        """delete attachment by its id and project id and return number of deleted rows"""

    @staticmethod
    @abstractmethod
    def create(actor_id: UUID, project_id: UUID, file: File) -> ProjectAttachment:
        """create attachment for a project"""

    @staticmethod
    @abstractmethod
    def _to_entity(model: Any) -> ProjectAttachment:
        """Parse orm-like object to domain entity"""


class ProjectRepository(ABC, metaclass=RepositoryExceptionWrapper):
    @staticmethod
    @abstractmethod
    def get(actor_id: UUID, project_id: UUID) -> Project | None:
        """get project within actor scope"""

    @staticmethod
    @abstractmethod
    def create(project: Project) -> Project:
        """create project"""

    @staticmethod
    @abstractmethod
    def _to_entity(model: Any) -> Project:
        """Parse orm-like object to domain entity"""


class ProjectDetailsRepository(ABC, metaclass=RepositoryExceptionWrapper):
    @staticmethod
    @abstractmethod
    def get(actor_id: UUID, project_id: UUID) -> ProjectDetails | None:
        """get project details within actor scope"""


class ProjectMembershipRepository(ABC, metaclass=RepositoryExceptionWrapper):
    @staticmethod
    @abstractmethod
    def get_permissions(actor_id: UUID, project_id: UUID) -> set[ProjectPermissions]:
        """Return the project permissions granted to the actor."""

    @staticmethod
    @abstractmethod
    def create(user_id: UUID, project_id: UUID, role: Role) -> None:
        """Create a membership granting the user the given role in the project."""


class TaskRepository(ABC, metaclass=RepositoryExceptionWrapper):
    @staticmethod
    @abstractmethod
    def list(
        actor_id: UUID,
        project_id: UUID,
        statuses: Collection[TaskStatus] | None,
        search: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[Task], int]:
        """Return one page of tasks in the project and the total number of matches."""

    @staticmethod
    @abstractmethod
    def _to_entity(model: Any) -> Task:
        """Parse orm-like object to domain entity"""


class ProjectMembershipInviteRepository(ABC, metaclass=RepositoryExceptionWrapper):
    @staticmethod
    @abstractmethod
    def exists(email: str, project_id: UUID) -> bool:
        """Check whether an invitation for this email already exists in the project."""

    @staticmethod
    @abstractmethod
    def get(project_id: UUID, invite_id: UUID) -> ProjectMembershipInvite | None:
        """Return the invitation with this id within the project, otherwise None."""

    @staticmethod
    @abstractmethod
    def create(invite: ProjectMembershipInvite) -> ProjectMembershipInvite:
        """Persist an invitation and return the stored entity."""

    @staticmethod
    @abstractmethod
    def delete(project_id: UUID, invite_id: UUID) -> int:
        """Delete an invitation and return the number of deleted rows."""

    @staticmethod
    @abstractmethod
    def _to_entity(model: Any) -> ProjectMembershipInvite:
        """Parse orm-like object to domain entity"""
