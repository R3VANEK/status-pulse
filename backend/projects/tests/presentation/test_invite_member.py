from uuid import uuid4

from django.contrib.auth.models import Group
from django.core import mail
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from projects.domain.enums import ProjectStatus
from projects.infrastructure.factories import (
    ProjectFactory,
    ProjectMembershipFactory,
)
from projects.infrastructure.models import ProjectMembershipInvite
from shared.domain.enums import Role
from shared.presentation.permissions.helpers import populate_permissions
from accounts.infrastructure.factories import UserFactory


class ProjectMemberInviteEndpointTests(APITestCase):
    def setUp(self) -> None:
        populate_permissions()

        self.actor = UserFactory(
            username="supervisor",
            email="supervisor@example.com",
            password="password123",
        )

        self.client.force_authenticate(self.actor)

        self.project = ProjectFactory(status=ProjectStatus.PLANNED)

        ProjectMembershipFactory(
            user=self.actor,
            project=self.project,
            group=Group.objects.get(name=Role.SUPERVISOR.value),
        )

    def get_url(self, project_id: object) -> str:
        return reverse("project-invite", kwargs={"project_id": project_id})

    def invite(self, email: str, role: str):

        return self.client.post(
            self.get_url(self.project.id),
            {
                "email": email,
                "role": role,
            },
            format="json",
        )

    def test_creates_invite_and_sends_email(self) -> None:

        invited_user = UserFactory(
            username="invited",
            email="invited@example.com",
            password="password123",
        )

        response = self.invite(
            email=invited_user.email,
            role=Role.STUDENT.value,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"ok": True})

        invite = ProjectMembershipInvite.objects.get(project=self.project)
        self.assertEqual(invite.invited_user, invited_user)
        self.assertEqual(invite.created_by, self.actor)
        self.assertEqual(invite.group.name, Role.STUDENT.value)
        self.assertEqual(invite.email, "invited@example.com")

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["invited@example.com"])
        self.assertIn(self.project.name, mail.outbox[0].body)
        self.assertIn(str(invite.id), mail.outbox[0].body)

    def test_rejects_user_without_permission(self) -> None:

        student = UserFactory(
            username="student",
            email="student@example.com",
            password="password123",
        )

        ProjectMembershipFactory(
            user=student,
            project=self.project,
            group=Group.objects.get(name=Role.STUDENT.value),
        )

        self.client.force_authenticate(student)

        response = self.invite(email="foo@example.pl", role=Role.STUDENT.value)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(
            ProjectMembershipInvite.objects.filter(project=self.project).exists()
        )

    def test_does_not_reveal_unknown_invited_user(self) -> None:

        response = self.invite(
            email="nobody@example.com",
            role=Role.STUDENT.value,
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"ok": True})

        self.assertFalse(
            ProjectMembershipInvite.objects.filter(project=self.project).exists()
        )
        self.assertEqual(mail.outbox, [])

    def test_returns_404_when_project_does_not_exist(self) -> None:
        response = self.client.post(
            self.get_url(uuid4()),
            {
                "email": "invited@example.com",
                "role": Role.STUDENT.value,
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
