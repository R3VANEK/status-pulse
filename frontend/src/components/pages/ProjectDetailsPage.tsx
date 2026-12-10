import { getRouteApi, Link } from "@tanstack/react-router";
import { MOCK_FILES } from "../../mocks/files";
import { MOCK_PROJECTS } from "../../mocks/projects";
import { MOCK_TASKS, MOCK_TASKS_TOTAL } from "../../mocks/tasks";
import { Button } from "../atoms/Button";
import { ProjectFilesSection } from "../organisms/ProjectFilesSection";
import { ProjectSummaryCard } from "../organisms/ProjectSummaryCard";
import { ProjectTasksSection } from "../organisms/ProjectTasksSection";

const route = getRouteApi("/projects/$projectId");

export function ProjectDetailsPage() {
  const { projectId } = route.useParams();
  const project = MOCK_PROJECTS.find((item) => item.id === projectId);

  if (!project) {
    return (
      <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
        <h1 className="text-fg text-2xl font-semibold">Project not found</h1>
        <Link
          to="/projects"
          className="text-primary mt-3 inline-block text-sm hover:underline"
        >
          Back to projects
        </Link>
      </main>
    );
  }

  return (
    <main className="mx-auto flex w-full max-w-6xl flex-col gap-6 px-4 py-6 md:px-8 md:py-8">
      <header className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div className="min-w-0">
          <h1 className="text-fg text-2xl font-bold md:text-[28px]">
            {project.name}
          </h1>
          <p className="text-fg-muted mt-1 text-sm">
            <Link to="/projects" className="hover:text-primary">
              Projects
            </Link>{" "}
            / {project.code} / Project details
          </p>
        </div>
        <Button className="w-full shrink-0 md:w-auto">+ Add task</Button>
      </header>

      <ProjectSummaryCard project={project} />

      <div className="mt-3 grid gap-7 lg:grid-cols-[minmax(0,1fr)_21.625rem] lg:items-start">
        <ProjectTasksSection tasks={MOCK_TASKS} total={MOCK_TASKS_TOTAL} />
        <ProjectFilesSection files={MOCK_FILES} />
      </div>
    </main>
  );
}
