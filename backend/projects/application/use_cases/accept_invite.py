from dataclasses import dataclass
from datetime import datetime, timezone
from uuid import UUID

from django.db import transaction

from projects.application.interfaces import (
    ProjectMembershipInviteRepository,
    ProjectMembershipRepository,
)
from projects.domain.exceptions import ProjectInviteNotFoundException
from shared.application.use_cases.base import (
    Command as BaseCommand,
    ResponseDTO as BaseResponseDTO,
    UseCase as BaseUseCase,
)
from shared.domain.enums import Role


@dataclass(frozen=True, slots=True)
class Command(BaseCommand):
    project_id: UUID
    invite_id: UUID


@dataclass(frozen=True, slots=True)
class ResponseDTO(BaseResponseDTO):
    project_id: UUID
    user_id: UUID
    role: Role


class UseCase(BaseUseCase):
    def __init__(
        self,
        memberships: type[ProjectMembershipRepository],
        invites: type[ProjectMembershipInviteRepository],
    ) -> None:
        self._memberships = memberships
        self._invites = invites

    # TODO: provide django-agnostic atomic transaction
    @transaction.atomic()
    def execute(self, command: Command) -> ResponseDTO:
        invite = self._invites.get(
            project_id=command.project_id,
            invite_id=command.invite_id,
        )
        if invite is None:
            raise ProjectInviteNotFoundException()

        invite.ensure_can_be_accepted(now=datetime.now(timezone.utc))

        if invite.id is None:
            raise RuntimeError("The invitation to accept has no ID.")

        deleted = self._invites.delete(
            project_id=invite.project_id,
            invite_id=invite.id,
        )
        if deleted != 1:
            raise ProjectInviteNotFoundException()

        self._memberships.create(
            user_id=invite.invited_user_id,
            project_id=invite.project_id,
            role=invite.role,
        )

        return ResponseDTO(
            project_id=invite.project_id,
            user_id=invite.invited_user_id,
            role=invite.role,
        )
