import { useState } from "react";
import { MOCK_PROJECTS, MOCK_PROJECTS_TOTAL } from "../../mocks/projects";
import type { NewProjectInput } from "../../types/project";
import { Button } from "../atoms/Button";
import { LogoutButton } from "../atoms/LogoutButton";
import { SearchInput } from "../atoms/SearchInput";
import { ProjectCard } from "../molecules/ProjectCard";
import { Modal } from "../organisms/Modal";
import { NewProjectForm } from "../organisms/NewProjectForm";
import { ProjectsTable } from "../organisms/ProjectsTable";

export function ProjectsPage() {
  const [isNewProjectOpen, setIsNewProjectOpen] = useState(false);

  const closeNewProject = () => setIsNewProjectOpen(false);

  const handleCreateProject = (values: NewProjectInput) => {
    console.log("Create project:", values);
    closeNewProject();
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
        <div className="flex flex-col gap-2 sm:flex-row">
          <LogoutButton />
          <Button
            className="w-full md:w-auto"
            onClick={() => setIsNewProjectOpen(true)}
          >
            + New project
          </Button>
        </div>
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
        <NewProjectForm
          onCancel={closeNewProject}
          onSubmit={handleCreateProject}
        />
      </Modal>
    </main>
  );
}
