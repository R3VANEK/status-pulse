from functools import wraps
from django.core.exceptions import PermissionDenied
from typing import cast
from rest_framework.request import Request
from projects.domain.exceptions import ProjectNotFoundException
from shared.domain.permissions import ROLE_PERMISSIONS, ProjectPermissions
from django.contrib.auth.models import Group, Permission  # noqa: E402


def permission_required(permission: ProjectPermissions):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            request = cast(Request, self.request)
            if not request.user.is_authenticated:
                raise PermissionDenied

            try:
                project_id = self.kwargs["project_id"]
            except KeyError:
                raise RuntimeError(
                    f"Cannot execute authorization. Did you forget to put 'project_id' kwarg in the {self.__class__.__name__} {self.request.method}?"
                )

            if (
                request.user.project_memberships.filter(
                    project_id=project_id, group__permissions__name=permission
                ).count()
                <= 0
            ):
                raise ProjectNotFoundException

            return func(self, *args, **kwargs)

        return wrapper

    return decorator


def populate_permissions() -> None:

    for role, permissions in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role.value)
        permissions_objs = Permission.objects.filter(
            name__in=[perm.value for perm in permissions]
        )
        group.permissions.add(*permissions_objs)
