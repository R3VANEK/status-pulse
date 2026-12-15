import { createFileRoute } from "@tanstack/react-router";
import { ProjectsPage } from "../../components/pages/ProjectsPage";
import { ApplicationLayout } from "../../components/organisms/ApplicationLayout";

export const Route = createFileRoute("/projects/")({
  component: ProjectsIndexRoute,
});

function ProjectsIndexRoute() {
  return (
    <ApplicationLayout>
      <ProjectsPage />
    </ApplicationLayout>
  );
}
