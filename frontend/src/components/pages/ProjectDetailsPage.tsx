import { getRouteApi } from "@tanstack/react-router";

const route = getRouteApi("/projects/$projectId");

export function ProjectDetailsPage() {
  const { projectId } = route.useParams();

  return (
    <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
      <h1 className="text-fg text-2xl font-semibold">Project {projectId}</h1>
    </main>
  );
}
