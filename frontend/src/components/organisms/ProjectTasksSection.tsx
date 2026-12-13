import { useState } from "react";
import { TASK_STATUS_LABELS, type Task } from "../../types/task";
import { SearchInput } from "../atoms/SearchInput";
import { FilterSelect } from "../molecules/FilterSelect";
import { Pagination } from "../molecules/Pagination";
import { TaskRow } from "../molecules/TaskRow";

const PAGE_SIZE = 4;

type ProjectTasksSectionProps = {
  tasks: Task[];
  total: number;
};

export function ProjectTasksSection({
  tasks,
  total,
}: ProjectTasksSectionProps) {
  const totalPages = Math.max(1, Math.ceil(total / PAGE_SIZE));
  const [statusFilter, setStatusFilter] = useState("");
  const statusOptions = Object.entries(TASK_STATUS_LABELS).map(
    ([value, label]) => ({ value, label }),
  );

  return (
    <section>
      <h2 className="text-fg text-lg font-bold">Tasks</h2>

      <div className="rounded-card border-line bg-surface mt-4 border p-5.5">
        <div className="flex items-center justify-between gap-4">
          <SearchInput
            placeholder="Search tasks…"
            aria-label="Search tasks"
            className="w-full max-w-97.5"
          />
          <FilterSelect
            label="Filter"
            options={statusOptions}
            value={statusFilter}
            onChange={setStatusFilter}
          />
        </div>

        <ul className="mt-4">
          {tasks.map((task) => (
            <TaskRow key={task.id} task={task} />
          ))}
        </ul>

        <div className="mt-6 flex items-center gap-4">
          <p className="text-fg-muted text-xs">
            1–{tasks.length} of {total}
          </p>
          <Pagination currentPage={1} totalPages={totalPages} />
        </div>
      </div>
    </section>
  );
}
