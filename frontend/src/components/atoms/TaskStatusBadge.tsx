import { TASK_STATUS_LABELS, type TaskStatus } from "../../types/task";
import { Badge, type BadgeTone } from "./Badge";

const STATUS_TONES: Record<TaskStatus, BadgeTone> = {
  todo: "primary",
  in_progress: "primary",
  done: "success",
};

type TaskStatusBadgeProps = {
  status: TaskStatus;
};

export function TaskStatusBadge({ status }: TaskStatusBadgeProps) {
  return (
    <Badge tone={STATUS_TONES[status]}>{TASK_STATUS_LABELS[status]}</Badge>
  );
}
