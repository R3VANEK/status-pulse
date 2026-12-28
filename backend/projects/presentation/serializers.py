from datetime import datetime
from uuid import UUID

from django.utils import timezone
from rest_framework import serializers
from projects.domain.enums import TaskStatus
from shared.domain.enums import Role
from shared.presentation.pagination.offset_limit import (
    Serializer as OffsetLimitPaginationSerializer,
)


class TimezoneAwareDateTimeField(serializers.DateTimeField):
    """DateTimeField that rejects naive datetimes instead of assuming a timezone."""

    def enforce_timezone(self, value: datetime) -> datetime:
        if timezone.is_naive(value):
            raise serializers.ValidationError("Datetime must include a timezone.")
        return super().enforce_timezone(value)


class CreateProjectRequestSerializer(serializers.Serializer):
    """Request body for creating a project."""

    name = serializers.CharField(max_length=60)
    description = serializers.CharField(
        max_length=200,
        required=False,
        allow_null=True,
        default=None,
    )
    deadline = TimezoneAwareDateTimeField()


class ProjectMemberInviteSerializer(serializers.Serializer):
    """Request body for inviting new project member."""

    email = serializers.EmailField(max_length=120)
    role = serializers.ChoiceField(choices=Role)


class ProjectDetailsAttachmentResponseSerializer(serializers.Serializer):
    """Attachment metadata returned by the project details endpoint."""

    id = serializers.UUIDField()
    name = serializers.CharField()
    size = serializers.IntegerField()


class ProjectMemberResponseSerializer(serializers.Serializer):
    """Member returned by the project details endpoint."""

    first_name = serializers.CharField()
    last_name = serializers.CharField()


class ProjectDetailsResponseSerializer(serializers.Serializer):
    """Project details returned by the project details endpoint."""

    name = serializers.CharField()
    description = serializers.CharField(allow_null=True)
    status = serializers.CharField()
    attachments = ProjectDetailsAttachmentResponseSerializer(many=True)
    members = ProjectMemberResponseSerializer(many=True)
    completed_tasks = serializers.IntegerField()
    total_tasks = serializers.IntegerField()


class TaskSerializer(OffsetLimitPaginationSerializer):
    """Query parameters for listing project tasks."""

    project_id = serializers.UUIDField()
    statuses = serializers.MultipleChoiceField(
        choices=TaskStatus,
        required=False,
        default=None,
    )
    search = serializers.CharField(
        max_length=200,
        required=False,
        allow_blank=True,
        default=None,
    )


class TaskResponseSerializer(serializers.Serializer):
    """Task returned by the project task listing endpoint."""

    id = serializers.UUIDField()
    name = serializers.CharField()
    description = serializers.CharField(allow_null=True)
    status = serializers.SerializerMethodField()
    deadline = serializers.DateTimeField()
    assigned_to = serializers.SerializerMethodField()
    assigned_to_name = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField()

    def get_status(self, task: object) -> str:
        return getattr(task, "status").value

    def get_assigned_to(self, task: object) -> str | None:
        user = getattr(task, "assigned_to", None)
        user_id: UUID | None = getattr(user, "id", None)
        return str(user_id) if user_id is not None else None

    def get_assigned_to_name(self, task: object) -> str | None:
        user = getattr(task, "assigned_to", None)
        if user is None:
            return None

        first_name = getattr(user, "first_name", "")
        surname = getattr(user, "surname", "")
        display_name = f"{first_name} {surname}".strip()
        return display_name or getattr(user, "username", None)

    def get_created_by(self, task: object) -> str | None:
        user = getattr(task, "created_by", None)
        user_id: UUID | None = getattr(user, "id", None)
        return str(user_id) if user_id is not None else None
