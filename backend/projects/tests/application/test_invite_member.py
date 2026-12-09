from dataclasses import replace
from datetime import datetime, timedelta, timezone
from unittest.mock import patch
from uuid import UUID, uuid4

from django.test import TestCase, override_settings

from accounts.application.interfaces import UserRepository
from accounts.domain.entities import User
from accounts.domain.value_objects import Email
from projects.application.interfaces import (
    ProjectMembershipInviteRepository,
    ProjectMembershipRepository,
    ProjectRepository,
)
from projects.application.use_cases import invite_member
from projects.domain.entities import Project, ProjectMembershipInvite
from projects.domain.enums import ProjectStatus
from projects.domain.exceptions import (
    MissingProjectPermissionException,
    ProjectInviteAlreadyExistsException,
    ProjectNotFoundException,
)
from shared.domain.enums import Role
from shared.domain.permissions import ProjectPermissions


class FakeProjectRepository(ProjectRepository):
    project: Project | None = None

    @staticmethod
    def get(actor_id: UUID, project_id: UUID) -> Project | None:
        project = FakeProjectRepository.project
        if project is None or project.id != project_id:
            return None
        return project

    @staticmethod
    def create(project: Project) -> Project:
        raise NotImplementedError

    @staticmethod
    def _to_entity(model: object) -> Project:
        raise NotImplementedError


class FakeProjectMembershipRepository(ProjectMembershipRepository):
    permissions: set[ProjectPermissions] = set()

    @staticmethod
    def get_permissions(actor_id: UUID, project_id: UUID) -> set[ProjectPermissions]:
        return FakeProjectMembershipRepository.permissions

    @staticmethod
    def create(user_id: UUID, project_id: UUID, role: Role) -> None:
        raise NotImplementedError


class FakeProjectMembershipInviteRepository(ProjectMembershipInviteRepository):
    invites: list[ProjectMembershipInvite] = []
    existing: bool = False

    @staticmethod
    def exists(email: str, project_id: UUID) -> bool:
        return FakeProjectMembershipInviteRepository.existing

    @staticmethod
    def get(project_id: UUID, invite_id: UUID) -> ProjectMembershipInvite | None:
        raise NotImplementedError

    @staticmethod
    def create(invite: ProjectMembershipInvite) -> ProjectMembershipInvite:
        saved = replace(invite, id=uuid4())
        FakeProjectMembershipInviteRepository.invites.append(saved)
        return saved

    @staticmethod
    def delete(project_id: UUID, invite_id: UUID) -> int:
        raise NotImplementedError

    @staticmethod
    def _to_entity(model: object) -> ProjectMembershipInvite:
        raise NotImplementedError


class FakeUserRepository(UserRepository):
    users: dict[str, User] = {}

    @staticmethod
    def exists_with_email(email: Email) -> bool:
        return email.value in FakeUserRepository.users

    @staticmethod
    def create(email: Email, password: str) -> User:
        raise NotImplementedError

    @staticmethod
    def get_by_credentials(email: Email, password: str) -> User | None:
        raise NotImplementedError

    @staticmethod
    def get_by_email(email: Email) -> User | None:
        return FakeUserRepository.users.get(email.value)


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


def make_user(email: str = "invited@example.com") -> User:
    return User(
        id=uuid4(),
        email=Email(email),
        username="invited",
        first_name="Invited",
        surname="User",
        phone_number="123456789",
    )


@override_settings(
    PROJECT_INVITE_EXPIRATION_DAYS=7,
    FRONTEND_URL="http://frontend.test",
)
class InviteMemberUseCaseTests(TestCase):
    def setUp(self) -> None:
        self.project = make_project()
        self.invited_user = make_user()
        FakeProjectRepository.project = self.project
        FakeProjectMembershipRepository.permissions = {ProjectPermissions.ADD_MEMBER}
        FakeProjectMembershipInviteRepository.invites = []
        FakeProjectMembershipInviteRepository.existing = False
        FakeUserRepository.users = {self.invited_user.email.value: self.invited_user}

        self.use_case = invite_member.UseCase(
            projects=FakeProjectRepository,
            memberships=FakeProjectMembershipRepository,
            invites=FakeProjectMembershipInviteRepository,
            users=FakeUserRepository(),
        )

    def _command(self, **overrides: object) -> invite_member.Command:
        data: dict[str, object] = {
            "actor_id": uuid4(),
            "project_id": self.project.id,
            "email": "Invited@Example.com",
            "role": Role.STUDENT,
        }
        data.update(overrides)
        return invite_member.Command(**data)  # type: ignore[arg-type]

    def test_creates_invite_and_sends_email(self) -> None:
        command = self._command()
        before = datetime.now(timezone.utc)

        with patch.object(invite_member, "InviteMemberEmail") as email_class:
            response = self.use_case.execute(command)

        self.assertEqual(len(FakeProjectMembershipInviteRepository.invites), 1)
        invite = FakeProjectMembershipInviteRepository.invites[0]
        self.assertEqual(response.id, invite.id)
        self.assertEqual(invite.project_id, self.project.id)
        self.assertEqual(invite.invited_user_id, self.invited_user.id)
        self.assertEqual(invite.created_by_id, command.actor_id)
        self.assertEqual(invite.email, "invited@example.com")
        self.assertEqual(invite.role, Role.STUDENT)
        self.assertGreaterEqual(invite.expires_at, before + timedelta(days=7))

        email_class.assert_called_once()
        email_kwargs = email_class.call_args.kwargs
        self.assertEqual(email_kwargs["project_name"], self.project.name)
        self.assertEqual(email_kwargs["invite_id"], invite.id)
        email_class.return_value.send.assert_called_once_with(
            recipients=["invited@example.com"]
        )

    def test_rejects_missing_project(self) -> None:
        with self.assertRaises(ProjectNotFoundException):
            self.use_case.execute(self._command(project_id=uuid4()))

    def test_rejects_actor_without_add_member_permission(self) -> None:
        FakeProjectMembershipRepository.permissions = {ProjectPermissions.VIEW_PROJECT}

        with patch.object(invite_member, "InviteMemberEmail") as email_class:
            with self.assertRaises(MissingProjectPermissionException):
                self.use_case.execute(self._command())

        email_class.assert_not_called()
        self.assertEqual(FakeProjectMembershipInviteRepository.invites, [])

    def test_returns_early_for_unknown_invited_user(self) -> None:
        with patch.object(invite_member, "InviteMemberEmail") as email_class:
            response = self.use_case.execute(self._command(email="nobody@example.com"))

        self.assertIsNone(response)
        email_class.assert_not_called()
        self.assertEqual(FakeProjectMembershipInviteRepository.invites, [])

    def test_rejects_duplicate_invite(self) -> None:
        FakeProjectMembershipInviteRepository.existing = True

        with self.assertRaises(ProjectInviteAlreadyExistsException):
            self.use_case.execute(self._command())
