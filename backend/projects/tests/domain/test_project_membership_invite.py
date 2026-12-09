from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from django.test import SimpleTestCase

from projects.domain.entities import Project, ProjectMembershipInvite
from projects.domain.enums import ProjectStatus
from projects.domain.exceptions import (
    ClosedProjectException,
    InvalidProjectInviteExpirationException,
    MissingProjectPermissionException,
    SelfProjectInviteException,
)
from shared.domain.enums import Role
from shared.domain.permissions import ProjectPermissions


def make_project(*, status: ProjectStatus = ProjectStatus.PLANNED) -> Project:
    now = datetime.now(timezone.utc)
    return Project(
        id=uuid4(),
        name="Project",
        description=None,
        attachments=[],
        status=status,
        deadline=now + timedelta(days=30),
        created_at=now,
    )


class ProjectMembershipInviteTests(SimpleTestCase):
    def _create_invite(
        self,
        *,
        project: Project | None = None,
        actor_permissions: set[ProjectPermissions] | None = None,
        actor_id: UUID | None = None,
        invited_user_id: UUID | None = None,
        now: datetime | None = None,
        expires_at: datetime | None = None,
    ) -> ProjectMembershipInvite:
        now = now or datetime.now(timezone.utc)
        return ProjectMembershipInvite.create(
            project=project or make_project(),
            actor_id=actor_id or uuid4(),
            actor_permissions=actor_permissions
            if actor_permissions is not None
            else {ProjectPermissions.ADD_MEMBER},
            invited_user_id=invited_user_id or uuid4(),
            email="invited@example.com",
            role=Role.STUDENT,
            now=now,
            expires_at=expires_at or now + timedelta(days=7),
        )

    def test_creates_invite_when_actor_can_add_members(self) -> None:
        project = make_project()
        actor_id = uuid4()
        invited_user_id = uuid4()

        invite = self._create_invite(
            project=project,
            actor_id=actor_id,
            invited_user_id=invited_user_id,
        )

        self.assertIsNone(invite.id)
        self.assertEqual(invite.project_id, project.id)
        self.assertEqual(invite.created_by_id, actor_id)
        self.assertEqual(invite.invited_user_id, invited_user_id)
        self.assertEqual(invite.role, Role.STUDENT)
        self.assertEqual(invite.email, "invited@example.com")

    def test_rejects_actor_without_add_member_permission(self) -> None:
        with self.assertRaises(MissingProjectPermissionException):
            self._create_invite(
                actor_permissions={ProjectPermissions.VIEW_PROJECT},
            )

    def test_rejects_self_invite(self) -> None:
        actor_id = uuid4()

        with self.assertRaises(SelfProjectInviteException):
            self._create_invite(
                actor_id=actor_id,
                invited_user_id=actor_id,
            )

    def test_rejects_invite_to_completed_project(self) -> None:
        with self.assertRaises(ClosedProjectException):
            self._create_invite(
                project=make_project(status=ProjectStatus.COMPLETED),
            )

    def test_rejects_expired_invite(self) -> None:
        now = datetime.now(timezone.utc)

        with self.assertRaises(InvalidProjectInviteExpirationException):
            self._create_invite(
                now=now,
                expires_at=now,
            )
