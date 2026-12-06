import { createFileRoute } from "@tanstack/react-router";
import { ProjectsPage } from "../components/pages/ProjectsPage";
import { ApplicationLayout } from "../components/organisms/Navbar";

export const Route = createFileRoute("/projects")({
  component: ProjectsRoute,
});

function ProjectsRoute() {
  return (
    <ApplicationLayout>
      <ProjectsPage />
    </ApplicationLayout>
  );
}
