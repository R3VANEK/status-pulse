from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from uuid import UUID

from django.conf import settings

from accounts.application.interfaces import UserRepository
from accounts.domain.value_objects import Email
from projects.application.interfaces import (
    ProjectMembershipInviteRepository,
    ProjectMembershipRepository,
    ProjectRepository,
)
from projects.domain.entities import ProjectMembershipInvite
from projects.domain.exceptions import (
    ProjectInviteAlreadyExistsException,
    ProjectNotFoundException,
)
from projects.presentation.emails.invite_member import (
    Email as InviteMemberEmail,
)
from shared.application.use_cases.base import (
    Command as BaseCommand,
    ResponseDTO as BaseResponseDTO,
    UseCase as BaseUseCase,
)
from shared.domain.enums import Role
from django.db import transaction


@dataclass(frozen=True, slots=True)
class Command(BaseCommand):
    actor_id: UUID
    project_id: UUID
    email: str
    role: Role


@dataclass(frozen=True, slots=True)
class ResponseDTO(BaseResponseDTO):
    id: UUID
    email: str
    role: Role
    expires_at: datetime


class UseCase(BaseUseCase):
    def __init__(
        self,
        projects: type[ProjectRepository],
        memberships: type[ProjectMembershipRepository],
        invites: type[ProjectMembershipInviteRepository],
        users: UserRepository,
    ) -> None:
        self._projects = projects
        self._memberships = memberships
        self._invites = invites
        self._users = users

    # TODO: provide django-agnostic atomic transaction
    @transaction.atomic()
    def execute(self, command: Command) -> ResponseDTO | None:
        project = self._projects.get(
            actor_id=command.actor_id,
            project_id=command.project_id,
        )
        if project is None:
            raise ProjectNotFoundException()

        actor_permissions = self._memberships.get_permissions(
            actor_id=command.actor_id,
            project_id=command.project_id,
        )

        ProjectMembershipInvite.ensure_actor_can_invite(
            actor_permissions=actor_permissions
        )

        invited_email = Email(command.email)
        invited_user = self._users.get_by_email(invited_email)

        if invited_user is None or invited_user.id is None:
            # do not leak information about not finding user by email
            return None

        if self._invites.exists(
            email=invited_email.value,
            project_id=command.project_id,
        ):
            raise ProjectInviteAlreadyExistsException(invited_email.value)

        now = datetime.now(timezone.utc)

        invite = ProjectMembershipInvite.create(
            project=project,
            actor_id=command.actor_id,
            actor_permissions=actor_permissions,
            invited_user_id=invited_user.id,
            email=invited_email.value,
            role=command.role,
            now=now,
            expires_at=now
            + timedelta(days=int(settings.PROJECT_INVITE_EXPIRATION_DAYS)),
        )

        saved_invite = self._invites.create(invite=invite)

        if saved_invite.id is None:
            raise RuntimeError("The saved invitation has no ID.")

        InviteMemberEmail(
            project_name=project.name,
            invite_id=saved_invite.id,
        ).send(recipients=[invited_email.value])

        return ResponseDTO(
            id=saved_invite.id,
            email=saved_invite.email,
            role=saved_invite.role,
            expires_at=saved_invite.expires_at,
        )
