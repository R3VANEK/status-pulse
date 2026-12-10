from typing import TypeVar
from rest_framework import serializers
from shared.application.use_cases.base import (
    Command as BaseCommand,
    ResponseDTO as BaseResponseDTO,
)
from dataclasses import dataclass
from abc import ABC

T = TypeVar("T")


class Serializer(serializers.Serializer):
    offset = serializers.IntegerField(min_value=0)
    limit = serializers.IntegerField(min_value=1)


@dataclass(frozen=True, slots=True)
class Command(ABC, BaseCommand):
    offset: int
    limit: int


@dataclass(frozen=True, slots=True)
class ResponseDTO[T](ABC, BaseResponseDTO):
    offset: int
    limit: int
    total_count: int
    data: list[T]
