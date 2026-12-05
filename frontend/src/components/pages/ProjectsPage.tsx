import { useState } from "react";
import { useCreateProject } from "../../api/projects";
import { MOCK_PROJECTS, MOCK_PROJECTS_TOTAL } from "../../mocks/projects";
import type { NewProjectInput } from "../../types/project";
import { Button } from "../atoms/Button";
import { SearchInput } from "../atoms/SearchInput";
import { ProjectCard } from "../molecules/ProjectCard";
import { Modal } from "../organisms/Modal";
import { NewProjectForm } from "../organisms/NewProjectForm";
import { ProjectsTable } from "../organisms/ProjectsTable";

export function ProjectsPage() {
  const [isNewProjectOpen, setIsNewProjectOpen] = useState(false);
  const createProjectMutation = useCreateProject();

  const closeNewProject = () => {
    createProjectMutation.reset();
    setIsNewProjectOpen(false);
  };

  const handleCreateProject = (values: NewProjectInput) => {
    const parsedDeadline = new Date(values.deadline);
    if (Number.isNaN(parsedDeadline.getTime())) return;

    createProjectMutation.mutate(
      {
        name: values.name.trim(),
        description: values.description.trim() || null,
        deadline: parsedDeadline.toISOString(),
        status: values.status,
      },
      {
        onSuccess: () => {
          createProjectMutation.reset();
          setIsNewProjectOpen(false);
        },
      },
    );
  };

  return (
    <main className="mx-auto flex w-full max-w-6xl flex-col gap-6 px-4 py-6 md:px-8 md:py-8">
      <header className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-fg text-2xl font-semibold md:text-3xl">
            Projects
          </h1>
          <p className="text-fg-muted mt-1 text-sm">
            <span className="md:hidden">Manage your team&apos;s work</span>
            <span className="hidden md:inline">
              Manage projects and your team&apos;s work
            </span>
          </p>
        </div>
        <Button
          className="w-full md:w-auto"
          onClick={() => setIsNewProjectOpen(true)}
        >
          + New project
        </Button>
      </header>

      <div className="hidden md:block">
        <ProjectsTable projects={MOCK_PROJECTS} total={MOCK_PROJECTS_TOTAL} />
      </div>

      <div className="flex flex-col gap-4 md:hidden">
        <SearchInput
          placeholder="Search projects…"
          aria-label="Search projects"
        />
        <ul className="flex flex-col gap-3">
          {MOCK_PROJECTS.map((project) => (
            <ProjectCard key={project.id} project={project} />
          ))}
        </ul>
      </div>

      <Modal
        isOpen={isNewProjectOpen}
        onClose={closeNewProject}
        title="New project"
        description="Fill in the basic project information."
      >
        {isNewProjectOpen && (
          <NewProjectForm
            onCancel={closeNewProject}
            onSubmit={handleCreateProject}
            isSubmitting={createProjectMutation.isPending}
            errorMessage={createProjectMutation.error?.message ?? null}
            fieldErrors={createProjectMutation.error?.fieldErrors}
          />
        )}
      </Modal>
    </main>
  );
}
