import { createFileRoute } from "@tanstack/react-router";
import { ProjectMembersPage } from "../../components/pages/ProjectMembersPage";

export const Route = createFileRoute("/project-members/$projectId")({
  component: ProjectMembersPage,
});
