import { createFileRoute } from "@tanstack/react-router";
import { loginRequired } from "../../auth/loginRequired";
import { ProjectsPage } from "../../components/pages/ProjectsPage";
import { ApplicationLayout } from "../../components/organisms/ApplicationLayout";

export const Route = createFileRoute("/projects/")({
  beforeLoad: loginRequired,
  component: ProjectsIndexRoute,
});

function ProjectsIndexRoute() {
  return (
    <ApplicationLayout>
      <ProjectsPage />
    </ApplicationLayout>
  );
}
