from datetime import timedelta
from uuid import uuid4

from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.infrastructure.factories import UserFactory
from projects.domain.enums import TaskStatus
from projects.infrastructure.factories import (
    ProjectAttachmentFactory,
    ProjectFactory,
    ProjectMembershipFactory,
    TaskFactory,
)
from shared.domain.enums import Role
from shared.presentation.permissions.helpers import populate_permissions


class ProjectDetailsEndpointTests(APITestCase):
    def setUp(self) -> None:
        populate_permissions()

        self.user = UserFactory(
            username="project-viewer",
            email="project-viewer@example.com",
            password="password123",
        )
        self.client.force_authenticate(self.user)

        self.project = ProjectFactory(name="Team project")
        ProjectMembershipFactory(
            user=self.user,
            project=self.project,
            group=Group.objects.get(name=Role.STUDENT.value),
        )

        self.url = reverse(
            "project-details",
            kwargs={"project_id": self.project.id},
        )

    def make_task(self, task_status: TaskStatus) -> object:
        return TaskFactory(
            project=self.project,
            status=task_status.value,
            deadline=timezone.now() + timedelta(days=7),
        )

    def test_returns_project_details(self) -> None:
        first_member = UserFactory(first_name="Jane", surname="Doe")
        second_member = UserFactory(first_name="John", surname="Smith")
        ProjectMembershipFactory(
            user=first_member,
            project=self.project,
            group=Group.objects.get(name=Role.STUDENT.value),
        )
        ProjectMembershipFactory(
            user=second_member,
            project=self.project,
            group=Group.objects.get(name=Role.SUPERVISOR.value),
        )

        attachment_one = ProjectAttachmentFactory(
            project=self.project,
            file_name="report.pdf",
            content_size=1024,
        )
        attachment_two = ProjectAttachmentFactory(
            project=self.project,
            file_name="notes.txt",
            content_size=256,
        )

        self.make_task(TaskStatus.COMPLETED)
        self.make_task(TaskStatus.PLANNED)
        self.make_task(TaskStatus.IN_PROGRESS)
        self.make_task(TaskStatus.COMPLETED)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], "Team project")
        self.assertEqual(response.data["description"], self.project.description)
        self.assertEqual(response.data["status"], self.project.status)
        self.assertEqual(response.data["completed_tasks"], 2)
        self.assertEqual(response.data["total_tasks"], 4)

        self.assertCountEqual(
            response.data["attachments"],
            [
                {
                    "id": str(attachment_one.id),
                    "name": "report.pdf",
                    "size": 1024,
                },
                {
                    "id": str(attachment_two.id),
                    "name": "notes.txt",
                    "size": 256,
                },
            ],
        )

        members = [
            (member["first_name"], member["last_name"])
            for member in response.data["members"]
        ]
        self.assertCountEqual(
            members,
            [
                (self.user.first_name, self.user.surname),
                ("Jane", "Doe"),
                ("John", "Smith"),
            ],
        )

    def test_returns_404_for_non_member(self) -> None:
        outsider = UserFactory(
            username="outsider",
            email="outsider@example.com",
            password="password123",
        )
        self.client.force_authenticate(outsider)

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.data.get("details"),
            "Specified project was not found",
        )

    def test_returns_404_when_project_does_not_exist(self) -> None:
        response = self.client.get(
            reverse(
                "project-details",
                kwargs={"project_id": uuid4()},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.data.get("details"),
            "Specified project was not found",
        )

    def test_rejects_unauthenticated_request(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.client.get(self.url)

        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )
