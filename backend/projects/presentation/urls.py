from django.urls import path
from projects.presentation import views

urlpatterns = [
    path(
        "<uuid:project_id>/attachments",
        view=views.ProjectAttachmentGeneralView.as_view(),
        name="project-attachments-general",
    ),
    path(
        "<uuid:project_id>/attachments/<uuid:attachment_id>",
        view=views.ProjectAttachmentDetailView.as_view(),
        name="project-attachments-detail",
    ),
    path(
        "",
        view=views.ProjectGeneralView.as_view(),
        name="project-create",
    ),
    path(
        "<uuid:project_id>",
        view=views.ProjectDetailsView.as_view(),
        name="project-details",
    ),
    path(
        "tasks",
        view=views.TaskGeneralView.as_view(),
        name="tasks",
    ),
    path(
        "<uuid:project_id>/members/invite",
        view=views.ProjectMemberInviteGeneralView.as_view(),
        name="project-invite",
    ),
    path(
        "<uuid:project_id>/members/invite/<uuid:invite_id>",
        view=views.ProjectMemberInviteView.as_view(),
        name="project-invite-accept",
    ),
]
