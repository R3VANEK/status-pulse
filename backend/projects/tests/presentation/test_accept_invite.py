from datetime import timedelta
from unittest.mock import patch
from uuid import uuid4

from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from accounts.infrastructure.factories import UserFactory
from projects.domain.enums import ProjectStatus
from projects.infrastructure.factories import (
    ProjectFactory,
    ProjectMembershipInviteFactory,
)
from projects.infrastructure.models import (
    ProjectMembership,
    ProjectMembershipInvite,
)
from projects.infrastructure.repositories import DjangoProjectMembershipInviteRepository
from shared.domain.enums import Role
from shared.presentation.permissions.helpers import populate_permissions


class AcceptProjectMemberInviteEndpointTests(APITestCase):
    def setUp(self) -> None:
        populate_permissions()

        self.invited_user = UserFactory(
            username="invited",
            email="invited@example.com",
            password="password123",
        )
        self.client.force_authenticate(self.invited_user)

        self.project = ProjectFactory(status=ProjectStatus.PLANNED)
        self.invite = ProjectMembershipInviteFactory(
            project=self.project,
            invited_user=self.invited_user,
            email=self.invited_user.email,
            group=Group.objects.get(name=Role.STUDENT.value),
        )

    def get_url(self, project_id: object, invite_id: object) -> str:
        return reverse(
            "project-invite-accept",
            kwargs={
                "project_id": project_id,
                "invite_id": invite_id,
            },
        )

    def accept(self, project_id: object, invite_id: object):
        return self.client.post(
            self.get_url(project_id=project_id, invite_id=invite_id),
            format="json",
        )

    def test_accepts_invite_and_replaces_it_with_membership(self) -> None:
        response = self.accept(self.project.id, self.invite.id)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"ok": True})

        membership = ProjectMembership.objects.get(
            user=self.invited_user,
            project=self.project,
        )
        self.assertEqual(membership.group_id, self.invite.group_id)
        self.assertFalse(
            ProjectMembershipInvite.objects.filter(id=self.invite.id).exists()
        )

    def test_returns_generic_404_when_invite_does_not_exist(self) -> None:
        response = self.accept(self.project.id, uuid4())

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.data.get("details"),
            "Specified project invitation was not found",
        )
        self.assertFalse(
            ProjectMembership.objects.filter(
                user=self.invited_user,
                project=self.project,
            ).exists()
        )

    def test_returns_404_when_invite_is_expired(self) -> None:
        created_at = timezone.now() - timedelta(days=2)
        ProjectMembershipInvite.objects.filter(id=self.invite.id).update(
            created_at=created_at,
            expires_at=created_at + timedelta(days=1),
        )

        response = self.accept(self.project.id, self.invite.id)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(
            response.data.get("details"),
            "Specified project invitation was not found",
        )
        self.assertFalse(
            ProjectMembership.objects.filter(
                user=self.invited_user,
                project=self.project,
            ).exists()
        )
        self.assertTrue(
            ProjectMembershipInvite.objects.filter(id=self.invite.id).exists()
        )

    @patch.object(DjangoProjectMembershipInviteRepository, "delete", return_value=0)
    def test_rolls_back_membership_when_invite_cannot_be_deleted(
        self,
        delete_invite,
    ) -> None:
        response = self.accept(self.project.id, self.invite.id)

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertFalse(
            ProjectMembership.objects.filter(
                user=self.invited_user,
                project=self.project,
            ).exists()
        )
        self.assertTrue(
            ProjectMembershipInvite.objects.filter(id=self.invite.id).exists()
        )
        delete_invite.assert_called_once()
