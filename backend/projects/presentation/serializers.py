from datetime import datetime

from django.utils import timezone
from rest_framework import serializers
from shared.domain.enums import Role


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
