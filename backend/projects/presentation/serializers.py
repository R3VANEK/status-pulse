from collections.abc import Mapping
from datetime import datetime
from typing import Any

from django.utils import timezone
from rest_framework import serializers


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


def format_serializer_errors(errors: Mapping[str, Any]) -> str:
    """Flatten DRF serializer errors into a single string for the 'details' field."""
    messages: list[str] = []
    for field, field_errors in errors.items():
        if isinstance(field_errors, list):
            joined = " ".join(str(err) for err in field_errors)
        else:
            joined = str(field_errors)
        messages.append(f"{field}: {joined}")
    return "; ".join(messages)
