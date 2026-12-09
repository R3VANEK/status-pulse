from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.infrastructure.factories import UserFactory
from projects.domain.enums import TaskStatus
from projects.infrastructure.factories import (
    ProjectFactory,
    ProjectMembershipFactory,
    TaskFactory,
)


class ListTasksEndpointTests(APITestCase):
    def setUp(self) -> None:
        self.actor = UserFactory(
            username="task-reader",
            email="task-reader@example.com",
            password="password123",
        )
        self.client.force_authenticate(self.actor)

        self.project = ProjectFactory()
        ProjectMembershipFactory(
            user=self.actor,
            project=self.project,
            group=None,
        )

        self.url = reverse("tasks")

    def list_tasks(self, **params: object):
        query = {
            "project_id": str(self.project.id),
            "offset": 0,
            "limit": 10,
            **params,
        }
        return self.client.get(self.url, query)

    def make_task(self, **overrides: object):
        data = {
            "project": self.project,
            "status": TaskStatus.PLANNED.value,
            "deadline": timezone.now() + timedelta(days=7),
        }
        data.update(overrides)
        return TaskFactory(**data)

    def test_lists_tasks_with_offset_limit_pagination(self) -> None:
        tasks = [self.make_task() for _ in range(3)]

        response = self.list_tasks(offset=0, limit=2)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["offset"], 0)
        self.assertEqual(response.data["limit"], 2)
        self.assertEqual(response.data["total_count"], 3)
        self.assertEqual(len(response.data["data"]), 2)

        second_page = self.list_tasks(offset=2, limit=2)

        self.assertEqual(second_page.status_code, status.HTTP_200_OK)
        self.assertEqual(second_page.data["total_count"], 3)
        self.assertEqual(len(second_page.data["data"]), 1)

        returned_ids = {task["id"] for task in response.data["data"]} | {
            task["id"] for task in second_page.data["data"]
        }
        self.assertEqual(returned_ids, {str(task.id) for task in tasks})

    def test_search_matches_task_name_or_description(self) -> None:
        name_match = self.make_task(name="Prepare alpha report")
        description_match = self.make_task(
            name="Other task",
            description="This one mentions alpha too",
        )
        self.make_task(name="Unrelated", description="Nothing to see here")

        response = self.list_tasks(search="alpha")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_count"], 2)
        self.assertEqual(
            {task["id"] for task in response.data["data"]},
            {str(name_match.id), str(description_match.id)},
        )

    def test_filters_by_statuses(self) -> None:
        planned = self.make_task(status=TaskStatus.PLANNED.value)
        completed = self.make_task(status=TaskStatus.COMPLETED.value)

        response = self.list_tasks(statuses=["planned", "completed"])

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total_count"], 2)
        self.assertEqual(
            {task["id"] for task in response.data["data"]},
            {str(planned.id), str(completed.id)},
        )

        response = self.list_tasks(statuses=["completed"])

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            [task["id"] for task in response.data["data"]],
            [str(completed.id)],
        )

    def test_rejects_non_member(self) -> None:
        outsider = UserFactory(
            username="outsider",
            email="outsider@example.com",
            password="password123",
        )
        self.client.force_authenticate(outsider)

        response = self.list_tasks()

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_validates_pagination_parameters(self) -> None:
        response = self.client.get(
            self.url,
            {"project_id": str(self.project.id), "offset": -1, "limit": 0},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("offset", response.data["details"])
        self.assertIn("limit", response.data["details"])

    def test_rejects_unauthenticated_request(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.list_tasks()

        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
        )
