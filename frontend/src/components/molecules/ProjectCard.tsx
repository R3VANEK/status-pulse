import type { Project } from "../../types/project";
import { StatusBadge } from "../atoms/StatusBadge";
import { Link } from "@tanstack/react-router";

type ProjectCardProps = {
  project: Project;
};

export function ProjectCard({ project }: ProjectCardProps) {
  return (
    <li className="border-line bg-surface rounded-xl border p-4">
      <Link
        to="/projects/$projectId"
        params={{ projectId: project.id }}
        className="text-fg hover:text-primary font-medium"
      >
        {project.name}
      </Link>
      <div className="mt-3 flex items-center justify-between gap-2">
        <p className="text-fg-muted text-sm">
          {project.code} • {project.tasksDone} / {project.tasksTotal} tasks
        </p>
        <StatusBadge status={project.status} />
      </div>
    </li>
  );
}
