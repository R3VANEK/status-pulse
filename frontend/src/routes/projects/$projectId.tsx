import { createFileRoute } from "@tanstack/react-router";
import { loginRequired } from "../../auth/loginRequired";
import { ProjectDetailsPage } from "../../components/pages/ProjectDetailsPage";
import { ApplicationLayout } from "../../components/organisms/ApplicationLayout";

export const Route = createFileRoute("/projects/$projectId")({
  beforeLoad: loginRequired,
  component: () => (
    <ApplicationLayout>
      <ProjectDetailsPage />
    </ApplicationLayout>
  ),
});
