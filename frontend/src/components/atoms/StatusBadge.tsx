import { PROJECT_STATUS_LABELS, type ProjectStatus } from "../../types/project";
import { Badge, type BadgeTone } from "./Badge";

const STATUS_TONES: Record<ProjectStatus, BadgeTone> = {
  planned: "primary",
  in_progress: "primary",
  completed: "success",
};

type StatusBadgeProps = {
  status: ProjectStatus;
};

export function StatusBadge({ status }: StatusBadgeProps) {
  return (
    <Badge tone={STATUS_TONES[status]}>{PROJECT_STATUS_LABELS[status]}</Badge>
  );
}
