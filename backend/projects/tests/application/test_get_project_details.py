from uuid import UUID, uuid4

from django.test import SimpleTestCase

from projects.application.interfaces import ProjectDetailsRepository
from projects.application.read_models import (
    ProjectDetails,
    ProjectDetailsAttachment,
    ProjectMember,
)
from projects.application.use_cases import get_project_details
from projects.domain.exceptions import ProjectNotFoundException


class FakeProjectDetailsRepository(ProjectDetailsRepository):
    details: ProjectDetails | None = None

    @staticmethod
    def get(actor_id: UUID, project_id: UUID) -> ProjectDetails | None:
        return FakeProjectDetailsRepository.details


class GetProjectDetailsUseCaseTests(SimpleTestCase):
    def setUp(self) -> None:
        self.use_case = get_project_details.UseCase(
            projects=FakeProjectDetailsRepository,
        )

    def test_returns_project_details(self) -> None:
        FakeProjectDetailsRepository.details = ProjectDetails(
            name="Project",
            description="Project description",
            status="in_progress",
            attachments=[
                ProjectDetailsAttachment(id=uuid4(), name="file.txt", size=10)
            ],
            members=[ProjectMember(first_name="Jane", last_name="Doe")],
            completed_tasks=3,
            total_tasks=4,
        )

        result = self.use_case.execute(
            get_project_details.Command(
                actor_id=uuid4(),
                project_id=uuid4(),
            )
        )

        self.assertEqual(result.name, "Project")
        self.assertEqual(result.completed_tasks, 3)
        self.assertEqual(result.total_tasks, 4)
        self.assertEqual(len(result.attachments), 1)
        self.assertEqual(len(result.members), 1)

    def test_raises_when_project_is_not_found(self) -> None:
        FakeProjectDetailsRepository.details = None

        with self.assertRaises(ProjectNotFoundException):
            self.use_case.execute(
                get_project_details.Command(
                    actor_id=uuid4(),
                    project_id=uuid4(),
                )
            )
