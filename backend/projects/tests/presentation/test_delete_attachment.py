from unittest.mock import patch
from uuid import UUID, uuid4

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from projects.application.use_cases import delete_attachment
from projects.domain.enums import ProjectStatus
from projects.infrastructure.factories import (
    ProjectAttachmentFactory,
    ProjectFactory,
    ProjectMembershipFactory,
)
from projects.infrastructure.models import ProjectAttachment, ProjectMembership
from shared.presentation.permissions.helpers import populate_permissions
from shared.tests.base import S3BaseTest


class DeleteAttachmentEndpointS3IntegrationTests(APITestCase, S3BaseTest):
    def setUp(self) -> None:
        super().setUp()
        populate_permissions()
        ProjectMembership.objects.create(
            user=self.user,
            project=self.project,
            group=Group.objects.get(name="Supervisor"),
        )

    def get_url(self, project_id: UUID, attachment_id: UUID) -> str:
        return reverse(
            "project-attachments-detail",
            kwargs={
                "project_id": project_id,
                "attachment_id": attachment_id,
            },
        )

    def test_deletes_attachment_from_db_and_s3(self) -> None:
        attachment = ProjectAttachmentFactory(
            save_to_s3=True,
            project=self.project,
            file=SimpleUploadedFile(
                "report.txt",
                b"hello there general kenobi",
                content_type="text/plain",
            ),
        )
        other_attachment = ProjectAttachmentFactory(
            save_to_s3=True,
            project=self.project,
            file=SimpleUploadedFile(
                "keep.txt",
                b"another attachment",
                content_type="text/plain",
            ),
        )

        file_name = attachment.file.name
        other_file_name = other_attachment.file.name
        self.created_file_names.extend([file_name, other_file_name])
        self.assert_s3_file_exists(file_name)
        self.assert_s3_file_exists(other_file_name)

        response = self.client.delete(self.get_url(self.project.id, attachment.id))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(ProjectAttachment.objects.filter(id=attachment.id).exists())
        self.assertEqual(
            list(ProjectAttachment.objects.values_list("id", flat=True)),
            [other_attachment.id],
        )
        self.assert_s3_file_does_not_exist(file_name)
        self.assert_s3_file_exists(other_file_name)


class DeleteAttachmentEndpointValidationTests(APITestCase):
    def setUp(self) -> None:
        populate_permissions()

        self.user = get_user_model().objects.create_user(
            username="test-user",
            email="test@example.com",
            password="password123",
        )
        self.client.force_authenticate(self.user)
        self.project = ProjectFactory(status=ProjectStatus.PLANNED)

        ProjectMembership.objects.create(
            user=self.user,
            project=self.project,
            group=Group.objects.get(name="Supervisor"),
        )

    def get_url(self, project_id: UUID, attachment_id: UUID) -> str:
        return reverse(
            "project-attachments-detail",
            kwargs={
                "project_id": project_id,
                "attachment_id": attachment_id,
            },
        )

    def test_permissions(self) -> None:

        user_with_random_membership = ProjectMembershipFactory().user

        user_without_membership = get_user_model().objects.create_user(
            username="no-membership-user",
            email="no-membership@example.com",
            password="password123",
        )

        users_not_passing = [
            user_with_random_membership,
            user_without_membership,
        ]

        for user in users_not_passing:
            self.client.force_authenticate(user)
            with patch.object(delete_attachment.UseCase, "execute") as mock_execute:
                response = self.client.delete(
                    self.get_url(project_id=self.project.id, attachment_id=uuid4())
                )

            self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
            mock_execute.assert_not_called()

    def test_returns_404_when_project_does_not_exist(self) -> None:
        response = self.client.delete(
            self.get_url(project_id=uuid4(), attachment_id=uuid4())
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.data.get("details"), "Specified project was not found"
        )

    def test_returns_404_when_attachment_does_not_exist(self) -> None:
        response = self.client.delete(
            self.get_url(project_id=self.project.id, attachment_id=uuid4())
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.data.get("details"), "Specified project attachment was not found"
        )
