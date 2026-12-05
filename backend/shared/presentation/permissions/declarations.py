from enum import StrEnum
from typing import Final

from django.core.exceptions import ImproperlyConfigured


class Role(StrEnum):
    STUDENT = "Student"
    SUPERVISOR = "Supervisor"


class ProjectPermissions(StrEnum):
    VIEW_PROJECT = "Can view project"
    DELETE_PROJECT = "Can delete project"
    EDIT_PROJECT = "Can change project"
    ADD_MEMBER = "Can add new person to the project"

    VIEW_PROJECT_ATTACHMENT = "Can view project attachment"
    ADD_PROJECT_ATTACHMENT = "Can add project attachment"
    DELETE_PROJECT_ATTACHMENT = "Can delete project attachment"


ROLE_PERMISSIONS: Final[dict[Role, list[ProjectPermissions]]] = {  # type: ignore
    Role.STUDENT: [
        ProjectPermissions.VIEW_PROJECT,
        ProjectPermissions.VIEW_PROJECT_ATTACHMENT,
        ProjectPermissions.ADD_PROJECT_ATTACHMENT,
        ProjectPermissions.DELETE_PROJECT_ATTACHMENT,
    ],
    Role.SUPERVISOR: [
        ProjectPermissions.VIEW_PROJECT,
        ProjectPermissions.DELETE_PROJECT,
        ProjectPermissions.EDIT_PROJECT,
        ProjectPermissions.ADD_MEMBER,
        ProjectPermissions.VIEW_PROJECT_ATTACHMENT,
        ProjectPermissions.ADD_PROJECT_ATTACHMENT,
        ProjectPermissions.DELETE_PROJECT_ATTACHMENT,
    ],
}


def validate_role_permissions() -> None:
    """Fail fast if `ROLE_PERMISSIONS` keys drift from `Role`."""
    known_roles = {role.value for role in Role}
    provided_roles = {
        role.value if isinstance(role, Role) else str(role) for role in ROLE_PERMISSIONS
    }
    if provided_roles != known_roles:
        raise ImproperlyConfigured(
            "ROLE_PERMISSIONS keys must match Role exactly. "
            f"missing={sorted(known_roles - provided_roles)} "
            f"unknown={sorted(provided_roles - known_roles)}"
        )
