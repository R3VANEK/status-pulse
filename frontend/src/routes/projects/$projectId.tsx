import { createFileRoute } from "@tanstack/react-router";
import { ProjectDetailsPage } from "../../components/pages/ProjectDetailsPage";
import { ApplicationLayout } from "../../components/organisms/ApplicationLayout";

export const Route = createFileRoute("/projects/$projectId")({
  component: ProjectDetailsRoute,
});

function ProjectDetailsRoute() {
  return (
    <ApplicationLayout>
      <ProjectDetailsPage />
    </ApplicationLayout>
  );
}
