from uuid import uuid4
from django.db import models
from django.utils import timezone
from projects.domain.enums import ProjectStatus, TaskStatus
from shared.infrastructure.models import Attachment
from accounts.infrastructure.models import User
from django.contrib.auth.models import Group


class Project(models.Model):
    ProjectStatusChoices = models.TextChoices(
        "ProjectStatusChoices",
        [(status.name, status.value) for status in ProjectStatus],
    )

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    name = models.CharField(max_length=60)
    description = models.CharField(max_length=200, null=True)
    status = models.CharField(max_length=20, choices=ProjectStatusChoices)
    created_at = models.DateTimeField(default=timezone.now)
    deadline = models.DateTimeField()

    class Meta:
        constraints = [
            models.CheckConstraint(
                name="project_deadline_after_creation",
                condition=models.Q(deadline__gte=models.F("created_at")),
            ),
        ]

        permissions = [
            ("add_new_person", "Can add new person to the project"),
        ]


class ProjectAttachment(Attachment):
    @property
    def instance_hash(self) -> str:
        return str(self.project_id)  # type: ignore

    @property
    def bucket_name(self) -> str:
        return "projects"

    id = models.UUIDField(
        primary_key=True,
        default=uuid4,
        editable=False,
    )

    project = models.ForeignKey(
        to=Project,
        related_name="attachments",
        on_delete=models.CASCADE,
    )


class ProjectMembership(models.Model):
    user = models.ForeignKey(
        to=User, on_delete=models.CASCADE, related_name="project_memberships"
    )
    project = models.ForeignKey(
        to=Project, on_delete=models.CASCADE, related_name="members"
    )
    group = models.ForeignKey(to=Group, on_delete=models.SET_NULL, null=True)

    def has_perm(self, permission: str) -> bool:
        if not self.group:
            return False

        return self.group.permissions.filter(name__iexact=permission).count() != 0

    class Meta:
        constraints = [
            models.UniqueConstraint(
                name="unique_project_members",
                fields=["user", "project"],
            )
        ]


class ProjectMembershipInvite(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)

    invited_user = models.ForeignKey(
        to=User, on_delete=models.CASCADE, related_name="project_invites"
    )

    email = models.EmailField()

    project = models.ForeignKey(
        to=Project, on_delete=models.CASCADE, related_name="invites"
    )

    group = models.ForeignKey(to=Group, on_delete=models.CASCADE)

    created_by = models.ForeignKey(
        to=User,
        on_delete=models.SET_NULL,
        related_name="created_project_invites",
        null=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                name="unique_invites",
                fields=["email", "project"],
            ),
            models.CheckConstraint(
                name="no_self_invite",
                condition=~models.Q(created_by=models.F("invited_user")),
            ),
            models.CheckConstraint(
                name="expires_after_creation",
                condition=models.Q(expires_at__gt=models.F("created_at")),
            ),
        ]


class Task(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)

    TaskStatusChoices = models.TextChoices(
        "TaskChoices",
        [(status.name, status.value) for status in TaskStatus],
    )

    name = models.CharField(max_length=120)
    description = models.TextField(max_length=1000, null=True)
    status = models.CharField(max_length=20, choices=TaskStatusChoices)
    deadline = models.DateTimeField()

    project = models.ForeignKey(
        to=Project, on_delete=models.CASCADE, related_name="tasks"
    )

    assigned_to = models.ForeignKey(
        to=User, on_delete=models.SET_NULL, null=True, related_name="assigned_tasks"
    )
    created_by = models.ForeignKey(
        to=User, on_delete=models.SET_NULL, null=True, related_name="created_tasks"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                name="task_deadline_after_creation",
                condition=models.Q(deadline__gte=models.F("created_at")),
            ),
        ]
