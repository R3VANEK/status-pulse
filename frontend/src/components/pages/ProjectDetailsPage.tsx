import { getRouteApi } from "@tanstack/react-router";
import { MOCK_PROJECTS } from "../../mocks/projects";

const route = getRouteApi("/projects/$projectId");

export function ProjectDetailsPage() {
  const { projectId } = route.useParams();
  const project = MOCK_PROJECTS.find((item) => item.id === projectId);

  if (!project) {
    return (
      <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
        <h1 className="text-fg text-2xl font-semibold">Project not found</h1>
      </main>
    );
  }

  return (
    <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
      <h1 className="text-fg text-2xl font-semibold">{project.name}</h1>
    </main>
  );
}
