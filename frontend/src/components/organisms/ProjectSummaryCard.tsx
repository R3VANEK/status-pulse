import type { Project } from "../../types/project";
import { Link } from "@tanstack/react-router";
import { StatusBadge } from "../atoms/StatusBadge";
import { ActionsMenu } from "../molecules/ActionsMenu";

type ProjectSummaryCardProps = {
  project: Project;
};

export function ProjectSummaryCard({ project }: ProjectSummaryCardProps) {
  return (
    <section className="rounded-card border-line bg-surface grid gap-6 border p-6 md:grid-cols-[12rem_minmax(0,1fr)_14rem_auto] md:items-start">
      <div>
        <h2 className="text-fg text-lg font-bold">{project.category}</h2>
        <div className="mt-4">
          <StatusBadge status={project.status} />
        </div>
      </div>

      <div>
        <p className="text-fg-muted text-xs">Team</p>
        <p className="text-fg mt-3 text-sm font-semibold">
          {project.team.join(" ")}
        </p>
        <Link
          to="/project-members/$projectId"
          params={{ projectId: project.id }}
          className="text-primary mt-2 inline-block text-xs font-semibold hover:underline"
        >
          View members
        </Link>
      </div>

      <div>
        <p className="text-fg-muted text-xs">Progress</p>
        <p className="text-fg mt-3 text-sm font-semibold">
          {project.tasksDone} of {project.tasksTotal} tasks
        </p>
      </div>

      <div className="flex items-center gap-2">
        <button
          type="button"
          className="text-primary text-[13px] font-semibold hover:underline"
        >
          Edit
        </button>
        <ActionsMenu />
      </div>
    </section>
  );
}
