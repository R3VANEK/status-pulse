import { getRouteApi, Link } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useState } from "react";
import {
  fetchProjectDetails,
  fetchProjectTasks,
} from "../../api/projectDetails";
import { PROJECT_TASK_PAGE_SIZE, type TaskStatus } from "../../types/task";
import { Button } from "../atoms/Button";
import { ProjectFilesSection } from "../organisms/ProjectFilesSection";
import { ProjectSummaryCard } from "../organisms/ProjectSummaryCard";
import { ProjectTasksSection } from "../organisms/ProjectTasksSection";

const route = getRouteApi("/projects/$projectId");

export function ProjectDetailsPage() {
  const { projectId } = route.useParams();
  const [currentPage, setCurrentPage] = useState(1);
  const [searchValue, setSearchValue] = useState("");
  const [statusFilter, setStatusFilter] = useState<TaskStatus | "">("");
  const projectQuery = useQuery({
    queryKey: ["projectDetails", projectId],
    queryFn: () => fetchProjectDetails(projectId),
  });
  const tasksQuery = useQuery({
    queryKey: [
      "projectTasks",
      projectId,
      currentPage,
      searchValue,
      statusFilter,
    ],
    queryFn: () =>
      fetchProjectTasks(
        projectId,
        (currentPage - 1) * PROJECT_TASK_PAGE_SIZE,
        PROJECT_TASK_PAGE_SIZE,
        searchValue,
        statusFilter || undefined,
      ),
  });

  if (projectQuery.isPending) {
    return (
      <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
        <p className="text-fg-muted text-sm">Loading project details…</p>
      </main>
    );
  }

  if (projectQuery.error || !projectQuery.data) {
    return (
      <main className="mx-auto w-full max-w-6xl px-4 py-6 md:px-8 md:py-8">
        <h1 className="text-fg text-2xl font-semibold">
          Could not load project
        </h1>
        <p className="text-fg-muted mt-2 text-sm">
          {projectQuery.error instanceof Error
            ? projectQuery.error.message
            : "Project details are unavailable."}
        </p>
        <Link
          to="/projects"
          className="text-primary mt-3 inline-block text-sm hover:underline"
        >
          Back to projects
        </Link>
      </main>
    );
  }

  const project = projectQuery.data;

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
            / Project details
          </p>
        </div>
        <Button className="w-full shrink-0 md:w-auto">+ Add task</Button>
      </header>

      <ProjectSummaryCard project={project} />

      <div className="mt-3 grid gap-7 lg:grid-cols-[minmax(0,1fr)_21.625rem] lg:items-start">
        <ProjectTasksSection
          tasks={tasksQuery.data?.tasks ?? []}
          total={tasksQuery.data?.total ?? 0}
          isLoading={tasksQuery.isPending}
          searchValue={searchValue}
          onSearchChange={(value) => {
            setSearchValue(value);
            setCurrentPage(1);
          }}
          onStatusChange={(value) => {
            setStatusFilter(value);
            setCurrentPage(1);
          }}
          currentPage={currentPage}
          onPageChange={setCurrentPage}
          error={
            tasksQuery.error instanceof Error
              ? tasksQuery.error.message
              : undefined
          }
        />
        <ProjectFilesSection
          files={project.attachments}
          projectId={projectId}
        />
      </div>
    </main>
  );
}
