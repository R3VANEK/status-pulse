import {
  PROJECT_TASK_PAGE_SIZE,
  TASK_STATUS_LABELS,
  type Task,
  type TaskStatus,
} from "../../types/task";
import { TaskRow } from "../molecules/TaskRow";
import { DataPanel } from "./DataPanel";

const STATUS_OPTIONS = Object.entries(TASK_STATUS_LABELS).map(
  ([value, label]) => ({ value, label }),
);

type ProjectTasksSectionProps = {
  tasks: Task[];
  total: number;
  isLoading?: boolean;
  error?: string;
  searchValue: string;
  onSearchChange: (value: string) => void;
  onStatusChange: (value: TaskStatus | "") => void;
  currentPage: number;
  onPageChange: (page: number) => void;
};

export function ProjectTasksSection({
  tasks,
  total,
  isLoading = false,
  error,
  searchValue,
  onSearchChange,
  onStatusChange,
  currentPage,
  onPageChange,
}: ProjectTasksSectionProps) {
  return (
    <section>
      <h2 className="text-fg text-lg font-bold">Tasks</h2>

      <div className="mt-4">
        <DataPanel
          searchLabel="Search tasks"
          searchPlaceholder="Search tasks…"
          filters={[{ id: "status", label: "Status", options: STATUS_OPTIONS }]}
          onFiltersChange={(values) =>
            onStatusChange((values.status as TaskStatus | undefined) ?? "")
          }
          searchValue={searchValue}
          onSearchChange={onSearchChange}
          currentPage={currentPage}
          onPageChange={onPageChange}
          shownCount={tasks.length}
          total={total}
          pageSize={PROJECT_TASK_PAGE_SIZE}
        >
          {isLoading ? (
            <p className="text-fg-muted py-6 text-sm">Loading tasks…</p>
          ) : error ? (
            <p className="text-danger py-6 text-sm" role="alert">
              {error}
            </p>
          ) : tasks.length ? (
            <ul>
              {tasks.map((task) => (
                <TaskRow key={task.id} task={task} />
              ))}
            </ul>
          ) : (
            <p className="text-fg-muted py-6 text-sm">No tasks yet.</p>
          )}
        </DataPanel>
      </div>
    </section>
  );
}
