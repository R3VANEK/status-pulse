from uuid import uuid4

from django.core.files.uploadedfile import SimpleUploadedFile

from accounts.infrastructure.factories import UserFactory
from projects.domain.enums import ProjectStatus
from projects.infrastructure.factories import (
    ProjectAttachmentFactory,
    ProjectFactory,
    ProjectMembershipFactory,
)
from projects.infrastructure.models import ProjectAttachment
from projects.infrastructure.repositories import (
    DjangoProjectAttachmentRepository,
    DjangoProjectRepository,
)
from shared.domain.entities import File
from shared.infrastructure.repositories import RepositoryException
from shared.tests.base import S3BaseTest


def make_file(name: str = "report.txt", content: bytes = b"content") -> File:
    return File(
        name=name,
        content=content,
        content_type="text/plain",
        content_size=len(content),
    )


class DjangoProjectRepositoryActorScopeTests(S3BaseTest):
    def test_get_returns_project_for_project_member(self) -> None:
        ProjectMembershipFactory(user=self.user, project=self.project, group=None)

        project = DjangoProjectRepository.get(
            actor_id=self.user.id, project_id=self.project.id
        )

        self.assertIsNotNone(project)
        self.assertEqual(project.id, self.project.id)  # type: ignore[union-attr]

    def test_get_returns_none_for_non_member_actor(self) -> None:
        other_user = UserFactory()

        project = DjangoProjectRepository.get(
            actor_id=other_user.id, project_id=self.project.id
        )

        self.assertIsNone(project)

    def test_get_returns_none_for_missing_project(self) -> None:
        ProjectMembershipFactory(user=self.user, project=self.project, group=None)

        project = DjangoProjectRepository.get(actor_id=self.user.id, project_id=uuid4())

        self.assertIsNone(project)


class DjangoProjectAttachmentRepositoryActorScopeTests(S3BaseTest):
    def setUp(self) -> None:
        super().setUp()
        ProjectMembershipFactory(user=self.user, project=self.project, group=None)
        self.attachment = ProjectAttachmentFactory(
            project=self.project,
            save_to_s3=True,
            file=SimpleUploadedFile(
                "report.txt", b"content", content_type="text/plain"
            ),
        )
        self.created_file_names.append(self.attachment.file.name)
        self.other_user = UserFactory()

    def test_get_returns_attachment_for_project_member(self) -> None:
        attachment = DjangoProjectAttachmentRepository.get(
            actor_id=self.user.id,
            project_id=self.project.id,
            attachment_id=self.attachment.id,
        )

        self.assertIsNotNone(attachment)
        self.assertEqual(attachment.file.name, "report.txt")  # type: ignore[union-attr]
        self.assertEqual(attachment.file.content, b"content")  # type: ignore[union-attr]

    def test_get_returns_none_for_non_member_actor(self) -> None:
        attachment = DjangoProjectAttachmentRepository.get(
            actor_id=self.other_user.id,
            project_id=self.project.id,
            attachment_id=self.attachment.id,
        )

        self.assertIsNone(attachment)

    def test_get_returns_none_for_attachment_in_other_project(self) -> None:
        other_project = ProjectFactory(status=ProjectStatus.PLANNED)
        ProjectMembershipFactory(user=self.user, project=other_project, group=None)

        attachment = DjangoProjectAttachmentRepository.get(
            actor_id=self.user.id,
            project_id=other_project.id,
            attachment_id=self.attachment.id,
        )

        self.assertIsNone(attachment)

    def test_get_returns_none_for_missing_attachment(self) -> None:
        attachment = DjangoProjectAttachmentRepository.get(
            actor_id=self.user.id,
            project_id=self.project.id,
            attachment_id=uuid4(),
        )

        self.assertIsNone(attachment)

    def test_create_creates_attachment_for_project_member(self) -> None:
        attachment = DjangoProjectAttachmentRepository.create(
            actor_id=self.user.id,
            project_id=self.project.id,
            file=make_file(),
        )

        self.assertIsNotNone(attachment.id)
        stored = ProjectAttachment.objects.get(id=attachment.id)
        self.assertEqual(stored.project_id, self.project.id)
        self.assertEqual(stored.file_name, "report.txt")
        self.created_file_names.append(stored.file.name)

    def test_create_rejects_non_member_actor(self) -> None:
        with self.assertRaises(RepositoryException):
            DjangoProjectAttachmentRepository.create(
                actor_id=self.other_user.id,
                project_id=self.project.id,
                file=make_file(),
            )

        self.assertEqual(
            ProjectAttachment.objects.filter(project=self.project).count(), 1
        )

    def test_create_rejects_missing_project(self) -> None:
        with self.assertRaises(RepositoryException):
            DjangoProjectAttachmentRepository.create(
                actor_id=self.user.id,
                project_id=uuid4(),
                file=make_file(),
            )

    def test_delete_deletes_attachment_for_project_member(self) -> None:
        deleted = DjangoProjectAttachmentRepository.delete(
            actor_id=self.user.id,
            project_id=self.project.id,
            attachment_id=self.attachment.id,
        )

        self.assertEqual(deleted, 1)
        self.assertFalse(
            ProjectAttachment.objects.filter(id=self.attachment.id).exists()
        )

    def test_delete_returns_zero_for_non_member_actor(self) -> None:
        deleted = DjangoProjectAttachmentRepository.delete(
            actor_id=self.other_user.id,
            project_id=self.project.id,
            attachment_id=self.attachment.id,
        )

        self.assertEqual(deleted, 0)
        self.assertTrue(
            ProjectAttachment.objects.filter(id=self.attachment.id).exists()
        )
