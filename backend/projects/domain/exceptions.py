from datetime import datetime
from shared.domain.exceptions import DomainException
from shared.domain.permissions import ProjectPermissions
from projects.domain.enums import ProjectStatus, TaskStatus


class InvalidProjectDeadlineException(DomainException):
    def __init__(self, deadline: datetime, created_at: datetime) -> None:
        super().__init__(
            f"Project's deadline of {deadline} can't be earlier than its created_at timestamp {created_at}"
        )


class IllegalProjectStateTransitionException(DomainException):
    def __init__(
        self, current_status: ProjectStatus, desired_status: ProjectStatus
    ) -> None:
        super().__init__(
            f"Transition from project's current status of {current_status} to {desired_status} is illegal"
        )


class ProjectNotFoundException(DomainException):
    """Raised when no project was found."""

    def __init__(self):
        super().__init__("Specified project was not found")


class ProjectInviteNotFoundException(DomainException):
    """Raised when no matching, non-expired project invitation was found."""

    def __init__(self):
        super().__init__("Specified project invitation was not found")


class ProjectAttachmentNotFoundException(DomainException):
    """Raised when no project attachment was found."""

    def __init__(self):
        super().__init__("Specified project attachment was not found")


class ClosedProjectException(DomainException):
    def __init__(self, action: str) -> None:
        super().__init__(f"Action {action} is prohibited on closed project")


class InvalidProjectAttachmentException(DomainException):
    def __init__(self, reason: str) -> None:
        super().__init__(f"Invalid project attachment: {reason}")


class MissingProjectPermissionException(DomainException):
    """Raised when the actor lacks a project permission required by a domain rule."""

    def __init__(self, permission: ProjectPermissions) -> None:
        super().__init__(f"Missing required project permission: {permission.value}")
        self.permission = permission


class ProjectInviteAlreadyExistsException(DomainException):
    """Raised when an invite for the same email and project already exists."""

    def __init__(self, email: str) -> None:
        super().__init__(f"An invitation for '{email}' already exists in this project")
        self.email = email


class SelfProjectInviteException(DomainException):
    """Raised when the actor tries to invite themselves to the project."""

    def __init__(self) -> None:
        super().__init__("You cannot invite yourself to the project")


class InvalidProjectInviteExpirationException(DomainException):
    """Raised when an invitation would already be expired when created."""

    def __init__(self) -> None:
        super().__init__("Invitation expiration must be in the future")


class InvalidTaskDeadlineException(DomainException):
    def __init__(self, deadline: datetime, created_at: datetime) -> None:
        super().__init__(
            f"Task's deadline of {deadline} can't be earlier than its created_at timestamp {created_at}"
        )


class IllegalTaskStateTransitionException(DomainException):
    def __init__(self, current_status: TaskStatus, desired_status: TaskStatus) -> None:
        super().__init__(
            f"Transition from task's current status of {current_status} to {desired_status} is illegal"
        )
