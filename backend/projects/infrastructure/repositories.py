from projects.infrastructure import models
from projects.domain import entities
from projects.application.interfaces import ProjectAttachmentRepository
from uuid import UUID

from django.core.files.base import ContentFile
from shared.domain.entities import File
from projects.domain.enums import ProjectStatus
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
