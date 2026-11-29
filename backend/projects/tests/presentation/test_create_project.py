from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework import status
from rest_framework.test import APITestCase

from projects.domain.enums import ProjectStatus
from projects.infrastructure.models import Project, ProjectAttachment


class CreateProjectEndpointTests(APITestCase):
    def setUp(self) -> None:
        user = get_user_model().objects.create_user(
            username="test-user",
            email="test@example.com",
            password="password123",
        )
        self.client.force_authenticate(user)
        self.url = reverse("project-create")
        self.deadline = timezone.now() + timedelta(days=7)
        self.payload = {
            "name": "Test Project",
            "deadline": self.deadline.isoformat(),
        }

    def test_creates_project(self) -> None:
        response = self.client.post(
            self.url,
            {**self.payload, "description": "Test Project"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Project.objects.count(), 1)
        project = Project.objects.get(id=response.data["id"])

        self.assertEqual(project.name, self.payload["name"])
        self.assertEqual(project.description, "Test Project")
        self.assertEqual(project.status, ProjectStatus.PLANNED.value)
        self.assertEqual(project.deadline, self.deadline)
        self.assertEqual(response.data["name"], project.name)
        self.assertEqual(response.data["description"], project.description)
        self.assertEqual(response.data["status"], project.status)
        self.assertEqual(parse_datetime(response.data["deadline"]), project.deadline)
        self.assertEqual(
            parse_datetime(response.data["created_at"]), project.created_at
        )
        self.assertLess(project.created_at, project.deadline)
        self.assertFalse(ProjectAttachment.objects.filter(project=project).exists())

    def test_description_is_optional_and_status_is_set_by_server(self) -> None:
        response = self.client.post(
            self.url,
            {**self.payload, "status": "completed"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        project = Project.objects.get(id=response.data["id"])
        self.assertIsNone(project.description)
        self.assertEqual(project.status, ProjectStatus.PLANNED.value)

    def test_rejects_invalid_data_without_creating_project(self) -> None:
        past_deadline = (timezone.now() - timedelta(days=1)).isoformat()

        cases = [
            ({"deadline": self.payload["deadline"]}, "name is required"),
            ({**self.payload, "name": "   "}, "name is required"),
            ({**self.payload, "name": "x" * 61}, "at most 60"),
            ({**self.payload, "description": "x" * 201}, "at most 200"),
            ({"name": self.payload["name"]}, "deadline is required"),
            ({**self.payload, "deadline": "2030-02-31T12:00:00Z"}, "ISO 8601"),
            ({**self.payload, "deadline": "2030-05-30T12:00:00"}, "with a timezone"),
            ({**self.payload, "deadline": past_deadline}, "later than its creation"),
        ]

        for payload, expected_details in cases:
            with self.subTest(payload=payload):
                response = self.client.post(self.url, payload, format="json")

                self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
                self.assertIn(expected_details, response.data["details"])
                self.assertFalse(Project.objects.exists())

    def test_rejects_unauthenticated_request(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.client.post(self.url, self.payload, format="json")

        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )
        self.assertFalse(Project.objects.exists())
