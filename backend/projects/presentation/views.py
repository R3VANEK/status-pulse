import logging
from typing import Any
from uuid import UUID

from django.http import HttpResponse
from django.utils.http import content_disposition_header
from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.infrastructure.repositories import DjangoUserRepository
from projects.application.use_cases import (
    accept_invite,
    delete_attachment,
    download_attachment,
    upload_attachment,
    create_project,
    get_project_details,
    invite_member,
    list_tasks,
)
from projects.domain.value_objects import MAX_ATTACHMENT_FILE_SIZE_BYTES
from projects.infrastructure.repositories import (
    DjangoProjectAttachmentRepository,
    DjangoProjectDetailsRepository,
    DjangoProjectMembershipInviteRepository,
    DjangoProjectMembershipRepository,
    DjangoProjectRepository,
    DjangoTaskRepository,
)
from projects.presentation.serializers import (
    CreateProjectRequestSerializer,
    ProjectDetailsResponseSerializer,
    ProjectMemberInviteSerializer,
    TaskResponseSerializer,
    TaskSerializer,
)
from shared.domain.permissions import ProjectPermissions
from shared.presentation.permissions.helpers import permission_required

LOGGER = logging.getLogger("projects")


class ProjectGeneralView(APIView):
    permission_classes = [IsAuthenticated]

    def post(
        self,
        request: Request,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        """Create a new project."""
        serializer = CreateProjectRequestSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(
                {"details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        command = create_project.Command(
            name=serializer.validated_data["name"],
            description=serializer.validated_data["description"],
            deadline=serializer.validated_data["deadline"],
        )
        use_case = create_project.UseCase(
            projects=DjangoProjectRepository,
        )

        result = use_case.execute(command)

        return Response(
            {
                "id": str(result.id),
                "name": result.name,
                "description": result.description,
                "status": result.status.value,
                "created_at": result.created_at.isoformat(),
                "deadline": result.deadline.isoformat(),
            },
            status=status.HTTP_201_CREATED,
        )


class ProjectDetailsView(APIView):
    @permission_required(ProjectPermissions.VIEW_PROJECT)
    @extend_schema(responses={200: ProjectDetailsResponseSerializer})
    def get(
        self,
        request: Request,
        project_id: UUID,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        """Return project details: attachments, members and task completion."""

        command = get_project_details.Command(
            actor_id=request.user.id,
            project_id=project_id,
        )
        use_case = get_project_details.UseCase(
            projects=DjangoProjectDetailsRepository,
        )
        result = use_case.execute(command)

        return Response(
            ProjectDetailsResponseSerializer(result).data,
            status=status.HTTP_200_OK,
        )


class ProjectAttachmentGeneralView(APIView):
    @permission_required(ProjectPermissions.ADD_PROJECT_ATTACHMENT)
    def post(
        self,
        request: Request,
        project_id: UUID,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        """Upload attachment to a project."""
        uploaded = request.FILES.get("file")
        if uploaded is None:
            return Response(
                {"details": "No file provided in the 'file' form field."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        content = uploaded.read(MAX_ATTACHMENT_FILE_SIZE_BYTES + 1)
        if len(content) > MAX_ATTACHMENT_FILE_SIZE_BYTES:
            return Response(
                {
                    "details": "Invalid project attachment: file size must be at most 5MB."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        command = upload_attachment.Command(
            actor_id=request.user.id,
            project_id=project_id,
            file_name=uploaded.name,
            content=content,
            content_type=uploaded.content_type or "application/octet-stream",
            content_size=len(content),
        )
        use_case = upload_attachment.UseCase(
            projects=DjangoProjectRepository,
            attachments=DjangoProjectAttachmentRepository,
        )
        result = use_case.execute(command)

        return Response(
            {
                "id": str(result.id),
                "project": str(result.project_id),
                "file_name": result.file_name,
                "upload_date": result.upload_date.isoformat(),
            },
            status=status.HTTP_201_CREATED,
        )


class ProjectAttachmentDetailView(APIView):
    @permission_required(ProjectPermissions.VIEW_PROJECT_ATTACHMENT)
    def get(
        self,
        request: Request,
        project_id: UUID,
        attachment_id: UUID,
        *args: Any,
        **kwargs: Any,
    ) -> HttpResponse:
        """Downloads the attachment as a file."""

        command = download_attachment.Command(
            actor_id=request.user.id,
            project_id=project_id,
            attachment_id=attachment_id,
        )
        use_case = download_attachment.UseCase(
            projects=DjangoProjectRepository,
            attachments=DjangoProjectAttachmentRepository,
        )
        result = use_case.execute(command)

        response = HttpResponse(
            result.file.content,
            content_type=result.file.content_type or "application/octet-stream",
        )
        disposition = content_disposition_header(
            as_attachment=True, filename=result.file.name
        )
        if disposition:
            response["Content-Disposition"] = disposition

        return response

    @permission_required(ProjectPermissions.DELETE_PROJECT_ATTACHMENT)
    def delete(
        self,
        request: Request,
        project_id: UUID,
        attachment_id: UUID,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        "delete project attachment"

        command = delete_attachment.Command(
            actor_id=request.user.id,
            project_id=project_id,
            attachment_id=attachment_id,
        )
        use_case = delete_attachment.UseCase(
            projects=DjangoProjectRepository,
            attachments=DjangoProjectAttachmentRepository,
        )
        use_case.execute(command)

        return Response(status=status.HTTP_204_NO_CONTENT)


class ProjectMemberInviteGeneralView(APIView):
    @permission_required(ProjectPermissions.ADD_MEMBER)
    @extend_schema(request=ProjectMemberInviteSerializer)
    def post(
        self,
        request: Request,
        project_id: UUID,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        """Invite new member to project."""

        serializer = ProjectMemberInviteSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(
                {"details": serializer.errors},
                status=status.HTTP_400_BAD_REQUEST,
            )

        command = invite_member.Command(
            actor_id=request.user.id,
            project_id=project_id,
            email=serializer.validated_data["email"],
            role=serializer.validated_data["role"],
        )
        use_case = invite_member.UseCase(
            projects=DjangoProjectRepository,
            memberships=DjangoProjectMembershipRepository,
            invites=DjangoProjectMembershipInviteRepository,
            users=DjangoUserRepository(),
        )

        use_case.execute(command)

        # If no errors were raised that means we either found user with email and sent it
        # or not and do not leak such information
        return Response(
            {"ok": True},
            status=status.HTTP_200_OK,
        )


class ProjectMemberInviteView(APIView):
    @extend_schema(request=None)
    def post(
        self,
        request: Request,
        project_id: UUID,
        invite_id: UUID,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        """Accept an existing project membership invitation."""

        command = accept_invite.Command(
            project_id=project_id,
            invite_id=invite_id,
        )
        use_case = accept_invite.UseCase(
            memberships=DjangoProjectMembershipRepository,
            invites=DjangoProjectMembershipInviteRepository,
        )

        use_case.execute(command)

        return Response(
            {"ok": True},
            status=status.HTTP_200_OK,
        )


class TaskGeneralView(APIView):
    permission_classes = [IsAuthenticated]

    @extend_schema(parameters=[TaskSerializer])
    def get(
        self,
        request: Request,
        *args: Any,
        **kwargs: Any,
    ) -> Response:
        """List tasks of a project using offset/limit pagination."""

        serializer = TaskSerializer(data=request.query_params)

        if not serializer.is_valid():
            return Response(
                status=status.HTTP_400_BAD_REQUEST,
                data={"details": serializer.errors},
            )

        command = list_tasks.Command(
            actor_id=request.user.id,
            project_id=serializer.validated_data["project_id"],
            statuses=serializer.validated_data["statuses"],
            search=serializer.validated_data["search"],
            offset=serializer.validated_data["offset"],
            limit=serializer.validated_data["limit"],
        )
        use_case = list_tasks.UseCase(
            projects=DjangoProjectRepository,
            tasks=DjangoTaskRepository,
        )
        result = use_case.execute(command)

        return Response(
            {
                "offset": result.offset,
                "limit": result.limit,
                "total_count": result.total_count,
                "data": TaskResponseSerializer(result.data, many=True).data,
            },
            status=status.HTTP_200_OK,
        )
