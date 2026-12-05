from datetime import timedelta
from typing import Any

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

    def test_description_and_status_are_optional_with_defaults(self) -> None:
        response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        project = Project.objects.get(id=response.data["id"])
        self.assertIsNone(project.description)
        self.assertEqual(project.status, ProjectStatus.PLANNED.value)

    def test_creates_project_with_selected_status(self) -> None:
        response = self.client.post(
            self.url,
            {**self.payload, "status": ProjectStatus.IN_PROGRESS.value},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        project = Project.objects.get(id=response.data["id"])
        self.assertEqual(project.status, ProjectStatus.IN_PROGRESS.value)
        self.assertEqual(response.data["status"], ProjectStatus.IN_PROGRESS.value)

    def _assert_invalid_request(
        self,
        payload: dict[str, Any],
        expected_field: str | None = None,
        expected_fragment: str | None = None,
    ) -> None:
        response = self.client.post(self.url, payload, format="json")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        details = response.data.get("details")
        if expected_field is not None:
            self.assertIsInstance(details, dict)
            self.assertIn(expected_field, details)
            field_errors = " ".join(str(err) for err in details[expected_field])
            self.assertTrue(field_errors.strip())
            if expected_fragment is not None:
                self.assertIn(expected_fragment.lower(), field_errors.lower())
        else:
            self.assertIsInstance(details, str)
            self.assertTrue(details.strip())
            if expected_fragment is not None:
                self.assertIn(expected_fragment.lower(), details.lower())
        self.assertFalse(Project.objects.exists())

    def test_validate_name(self) -> None:
        self._assert_invalid_request(
            {"deadline": self.payload["deadline"]},
            expected_field="name",
        )
        self._assert_invalid_request(
            {**self.payload, "name": "   "},
            expected_field="name",
        )
        self._assert_invalid_request(
            {**self.payload, "name": "x" * 61},
            expected_field="name",
            expected_fragment="60",
        )

    def test_validate_description(self) -> None:
        self._assert_invalid_request(
            {**self.payload, "description": "x" * 201},
            expected_field="description",
            expected_fragment="200",
        )

    def test_validate_deadline(self) -> None:
        past_deadline = (timezone.now() - timedelta(days=1)).isoformat()

        self._assert_invalid_request(
            {"name": self.payload["name"]},
            expected_field="deadline",
        )
        self._assert_invalid_request(
            {**self.payload, "deadline": "not-a-date"},
            expected_field="deadline",
        )
        self._assert_invalid_request(
            {**self.payload, "deadline": "2030-02-31T12:00:00Z"},
            expected_field="deadline",
        )
        self._assert_invalid_request(
            {**self.payload, "deadline": "2030-05-30T12:00:00"},
            expected_field="deadline",
            expected_fragment="timezone",
        )
        self._assert_invalid_request(
            {**self.payload, "deadline": past_deadline},
            expected_fragment="deadline",
        )

    def test_validate_status(self) -> None:
        self._assert_invalid_request(
            {**self.payload, "status": "invalid_status"},
            expected_field="status",
        )

    def test_rejects_unauthenticated_request(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.client.post(self.url, self.payload, format="json")

        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )
        self.assertFalse(Project.objects.exists())
