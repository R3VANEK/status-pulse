import { getRouteApi, Link } from "@tanstack/react-router";
import { MOCK_PROJECTS } from "../../mocks/projects";
import { ProjectMembersPanel } from "../organisms/ProjectMembersPanel";

const route = getRouteApi("/project-members/$projectId");

export function ProjectMembersPage() {
  const { projectId } = route.useParams();
  const project = MOCK_PROJECTS.find((item) => item.id === projectId);

  if (!project) {
    return (
      <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
        <h1 className="text-fg text-2xl font-semibold">
          Nie znaleziono projektu
        </h1>
        <Link
          to="/projects"
          className="text-primary mt-3 inline-block text-sm hover:underline"
        >
          Wróć do projektów
        </Link>
      </main>
    );
  }

  return <ProjectMembersPanel project={project} />;
}
