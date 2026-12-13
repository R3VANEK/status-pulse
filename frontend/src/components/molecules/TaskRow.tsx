import type { Task } from "../../types/task";
import { formatShortDate } from "../../utils/format";
import { TaskStatusBadge } from "../atoms/TaskStatusBadge";

type TaskRowProps = {
  task: Task;
};

export function TaskRow({ task }: TaskRowProps) {
  return (
    <li className="border-line grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4 border-t py-3.5 first:border-t-0 sm:grid-cols-[minmax(0,1fr)_10rem_5rem_4rem]">
      <p className="text-fg truncate text-sm font-semibold">{task.title}</p>
      <div>
        <TaskStatusBadge status={task.status} />
      </div>
      <span className="text-fg-muted hidden text-xs sm:block">
        {task.assignee}
      </span>
      <span className="text-fg-muted hidden text-xs sm:block">
        {formatShortDate(task.dueDate)}
      </span>
    </li>
  );
}
