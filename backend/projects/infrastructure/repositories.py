from collections.abc import Collection
from projects.infrastructure import models
from projects.application import read_models
from projects.domain import entities
from projects.application.interfaces import (
    ProjectAttachmentRepository,
    ProjectDetailsRepository,
    ProjectMembershipInviteRepository,
    ProjectMembershipRepository,
    TaskRepository,
)
from uuid import UUID

from django.contrib.auth.models import Group
from django.core.files.base import ContentFile
from django.db.models import Q
from accounts.domain.entities import User
from accounts.domain.value_objects import Email
from shared.domain.entities import File
from shared.domain.enums import Role
from shared.domain.permissions import ProjectPermissions
from projects.domain.enums import ProjectStatus, TaskStatus
from shared.infrastructure.repositories import (
    RepositoryException,
    TooManyRecordsReturnedException,
)
from projects.application.interfaces import ProjectRepository


class DjangoProjectRepository(ProjectRepository):
    @staticmethod
    def get(actor_id: UUID, project_id: UUID) -> entities.Project | None:  # type: ignore
        """get project within actor scope"""

        projects = models.Project.objects.filter(
            id=project_id, members__user_id=actor_id
        )

        if projects is None or len(projects) <= 0:
            return None

        if len(projects) != 1:
            raise TooManyRecordsReturnedException()

        project = projects[0]

        return DjangoProjectRepository._to_entity(model=project)

    @staticmethod
    def create(project: entities.Project) -> entities.Project:  # type: ignore
        """create project"""

        model = models.Project.objects.create(
            name=project.name,
            description=project.description,
            status=project.status.value,
            created_at=project.created_at,
            deadline=project.deadline,
        )

        return DjangoProjectRepository._to_entity(model=model)

    @staticmethod
    def _to_entity(model: models.Project) -> entities.Project:
        """Parse orm-like object to domain entity"""

        model_attachments: list[models.ProjectAttachment] = list(
            model.attachments.all()
        )  # type: ignore
        entity_attachments: list[entities.ProjectAttachment] = []

        for attachment in model_attachments:
            entity_attachments.append(
                DjangoProjectAttachmentRepository._to_entity(attachment)
            )

        return entities.Project(
            id=model.id,
            name=model.name,
            description=model.description,
            status=ProjectStatus(model.status),
            deadline=model.deadline,
            created_at=model.created_at,
            attachments=entity_attachments,
        )


class DjangoProjectDetailsRepository(ProjectDetailsRepository):
    @staticmethod
    def get(actor_id: UUID, project_id: UUID) -> read_models.ProjectDetails | None:  # type: ignore
        """get project details within actor scope"""

        project = (
            models.Project.objects.filter(
                id=project_id,
                members__user_id=actor_id,
            )
            .prefetch_related("attachments", "members__user")
            .first()
        )

        if project is None:
            return None

        attachments = [
            read_models.ProjectDetailsAttachment(
                id=attachment.id,
                name=attachment.file_name,
                size=attachment.content_size,
            )
            for attachment in project.attachments.all()  # type: ignore
        ]
        members = [
            read_models.ProjectMember(
                first_name=membership.user.first_name,
                last_name=membership.user.surname,
            )
            for membership in project.members.all()  # type: ignore
        ]
        total_tasks = project.tasks.count()  # type: ignore
        completed_tasks = project.tasks.filter(  # type: ignore
            status=TaskStatus.COMPLETED.value
        ).count()

        return read_models.ProjectDetails(
            name=project.name,
            description=project.description,
            status=project.status,
            attachments=attachments,
            members=members,
            completed_tasks=completed_tasks,
            total_tasks=total_tasks,
        )


class DjangoTaskRepository(TaskRepository):
    @staticmethod
    def list(
        actor_id: UUID,
        project_id: UUID,
        statuses: Collection[TaskStatus] | None,
        search: str | None,
        offset: int,
        limit: int,
    ) -> tuple[list[entities.Task], int]:  # type: ignore
        """Return one page of tasks in the project and the total number of matches."""

        tasks = models.Task.objects.filter(
            project_id=project_id,
            project__members__user_id=actor_id,
        )

        if statuses:
            tasks = tasks.filter(status__in=[status.value for status in statuses])

        if search:
            tasks = tasks.filter(
                Q(name__icontains=search) | Q(description__icontains=search)
            )

        total_count = tasks.count()
        page = tasks.select_related("assigned_to", "created_by").order_by(
            "-created_at", "-id"
        )[offset : offset + limit]

        return (
            [DjangoTaskRepository._to_entity(model=model) for model in page],
            total_count,
        )

    @staticmethod
    def _to_entity(model: models.Task) -> entities.Task:
        """Parse orm-like object to domain entity"""

        return entities.Task(
            id=model.id,
            name=model.name,
            description=model.description,
            status=TaskStatus(model.status),
            deadline=model.deadline,
            assigned_to=DjangoTaskRepository._to_user(model.assigned_to),
            created_by=DjangoTaskRepository._to_user(model.created_by),
            created_at=model.created_at,
        )

    @staticmethod
    def _to_user(model: models.User | None) -> User | None:
        if model is None:
            return None

        return User(
            id=model.id,
            email=Email(model.email),
            username=model.username,
            first_name=model.first_name,
            surname=model.surname,
            phone_number=model.phone_number or "",
            is_active=model.is_active,
        )


class DjangoProjectAttachmentRepository(ProjectAttachmentRepository):
    @staticmethod
    def get(
        actor_id: UUID, project_id: UUID, attachment_id: UUID
    ) -> entities.ProjectAttachment | None:  # type: ignore
        """get attachment by project id and its id within actor scope"""

        try:
            attachment = models.ProjectAttachment.objects.get(
                id=attachment_id,
                project_id=project_id,
                project__members__user_id=actor_id,
            )
        except models.ProjectAttachment.DoesNotExist:
            return None

        return DjangoProjectAttachmentRepository._to_entity(attachment)

    @staticmethod
    def delete(actor_id: UUID, project_id: UUID, attachment_id: UUID) -> int:  # type: ignore
        """delete attachment by its id and project id and return number of deleted rows"""

        attachments = models.ProjectAttachment.objects.filter(
            id=attachment_id,
            project_id=project_id,
            project__members__user_id=actor_id,
        )
        for attachment in attachments:
            attachment.file.delete(save=False)
        return attachments.delete()[0]

    @staticmethod
    def create(
        actor_id: UUID, project_id: UUID, file: File
    ) -> entities.ProjectAttachment:  # type: ignore
        """create attachment for a project"""

        project_in_actor_scope = models.Project.objects.filter(
            id=project_id, members__user_id=actor_id
        ).exists()
        if not project_in_actor_scope:
            raise RepositoryException(
                "Cannot create attachment: actor is not a member of the project"
            )

        attachment = models.ProjectAttachment.objects.create(
            project_id=project_id,
            file_name=file.name,
            content_type=file.content_type,
            content_size=file.content_size,
            file=ContentFile(file.content, name=file.name),
        )

        return DjangoProjectAttachmentRepository._to_entity(attachment)

    @staticmethod
    def _to_entity(model: models.ProjectAttachment) -> entities.ProjectAttachment:
        """Parse orm-like object to domain entity"""
        with model.file.open("rb") as stored_file:
            content = stored_file.read()

        return entities.ProjectAttachment(
            id=model.id,
            upload_date=model.upload_date,
            file=File(
                name=model.file_name,
                content=content,
                content_type=model.content_type,
                content_size=model.content_size,
            ),
        )


class DjangoProjectMembershipRepository(ProjectMembershipRepository):
    @staticmethod
    def get_permissions(actor_id: UUID, project_id: UUID) -> set[ProjectPermissions]:
        """Return the project permissions granted to the actor."""

        permission_names = (
            models.ProjectMembership.objects.filter(
                user_id=actor_id,
                project_id=project_id,
            )
            .exclude(group__isnull=True)
            .values_list("group__permissions__name", flat=True)
        )

        permissions: set[ProjectPermissions] = set()
        for name in permission_names:
            try:
                permissions.add(ProjectPermissions(name))
            except ValueError:
                # Ignore permissions that are not declared by the project domain.
                continue

        return permissions

    @staticmethod
    def create(user_id: UUID, project_id: UUID, role: Role) -> None:  # type: ignore
        """Create a membership granting the user the given role in the project."""

        group = Group.objects.get(name=role.value)

        models.ProjectMembership.objects.create(
            user_id=user_id,
            project_id=project_id,
            group=group,
        )


class DjangoProjectMembershipInviteRepository(ProjectMembershipInviteRepository):
    @staticmethod
    def exists(email: str, project_id: UUID) -> bool:
        """Check whether an invitation for this email already exists in the project."""

        return models.ProjectMembershipInvite.objects.filter(
            email__iexact=email,
            project_id=project_id,
        ).exists()

    @staticmethod
    def get(
        project_id: UUID, invite_id: UUID
    ) -> entities.ProjectMembershipInvite | None:  # type: ignore
        """Return the invitation with this id within the project, otherwise None."""

        try:
            invite = models.ProjectMembershipInvite.objects.get(
                id=invite_id,
                project_id=project_id,
            )
        except models.ProjectMembershipInvite.DoesNotExist:
            return None

        return DjangoProjectMembershipInviteRepository._to_entity(invite)

    @staticmethod
    def create(
        invite: entities.ProjectMembershipInvite,
    ) -> entities.ProjectMembershipInvite:
        """Persist an invitation and return the stored entity."""

        group = Group.objects.get(name=invite.role.value)

        model = models.ProjectMembershipInvite.objects.create(
            invited_user_id=invite.invited_user_id,
            email=invite.email,
            project_id=invite.project_id,
            group=group,
            created_by_id=invite.created_by_id,
            expires_at=invite.expires_at,
        )

        return DjangoProjectMembershipInviteRepository._to_entity(model=model)

    @staticmethod
    def delete(project_id: UUID, invite_id: UUID) -> int:  # type: ignore
        """Delete an invitation and return the number of deleted rows."""

        return models.ProjectMembershipInvite.objects.filter(
            id=invite_id,
            project_id=project_id,
        ).delete()[0]

    @staticmethod
    def _to_entity(
        model: models.ProjectMembershipInvite,
    ) -> entities.ProjectMembershipInvite:
        """Parse orm-like object to domain entity"""

        return entities.ProjectMembershipInvite(
            id=model.id,
            project_id=model.project_id,  # type: ignore[arg-type]
            invited_user_id=model.invited_user_id,  # type: ignore[arg-type]
            email=model.email,
            role=Role(model.group.name),
            created_by_id=model.created_by_id,  # type: ignore[arg-type]
            created_at=model.created_at,
            expires_at=model.expires_at,
        )
