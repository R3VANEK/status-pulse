from projects.domain import exceptions as domain_exceptions
from typing import Final
from rest_framework import status

EXCEPTION_MAPPER: Final[dict[type[BaseException], int]] = {
    domain_exceptions.ProjectNotFoundException: status.HTTP_404_NOT_FOUND,
    domain_exceptions.ProjectInviteNotFoundException: status.HTTP_404_NOT_FOUND,
    domain_exceptions.ClosedProjectException: status.HTTP_409_CONFLICT,
    domain_exceptions.IllegalProjectStateTransitionException: status.HTTP_409_CONFLICT,
    domain_exceptions.InvalidProjectDeadlineException: status.HTTP_400_BAD_REQUEST,
    domain_exceptions.ProjectAttachmentNotFoundException: status.HTTP_404_NOT_FOUND,
    domain_exceptions.InvalidProjectAttachmentException: status.HTTP_400_BAD_REQUEST,
    domain_exceptions.MissingProjectPermissionException: status.HTTP_403_FORBIDDEN,
    domain_exceptions.ProjectInviteAlreadyExistsException: status.HTTP_409_CONFLICT,
    domain_exceptions.SelfProjectInviteException: status.HTTP_400_BAD_REQUEST,
    domain_exceptions.InvalidProjectInviteExpirationException: status.HTTP_400_BAD_REQUEST,
}
