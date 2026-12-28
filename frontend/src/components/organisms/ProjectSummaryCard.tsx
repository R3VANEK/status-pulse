import type { ProjectDetails } from "../../types/project";
import { StatusBadge } from "../atoms/StatusBadge";
import { ActionsMenu } from "../molecules/ActionsMenu";

type ProjectSummaryCardProps = {
  project: ProjectDetails;
};

export function ProjectSummaryCard({ project }: ProjectSummaryCardProps) {
  const memberInitials = project.members
    .map((member) => `${member.firstName[0] ?? ""}${member.lastName[0] ?? ""}`)
    .filter(Boolean);

  return (
    <section className="rounded-card border-line bg-surface grid gap-6 border p-6 md:grid-cols-[12rem_minmax(0,1fr)_14rem_auto] md:items-start">
      <div>
        <h2 className="text-fg text-lg font-bold">
          {project.description || "Project"}
        </h2>
        <div className="mt-4">
          <StatusBadge status={project.status} />
        </div>
      </div>

      <div>
        <p className="text-fg-muted text-xs">Team</p>
        <p className="text-fg mt-3 text-sm font-semibold">
          {memberInitials.join(" ") || "No members"}
          <button type="button" className="text-primary ml-3 hover:underline">
            + Add person
          </button>
        </p>
      </div>

      <div>
        <p className="text-fg-muted text-xs">Progress</p>
        <p className="text-fg mt-3 text-sm font-semibold">
          {project.completedTasks} of {project.totalTasks} tasks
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
