import { TASK_STATUS_LABELS, type Task } from "../../types/task";
import { TaskRow } from "../molecules/TaskRow";
import { DataPanel } from "./DataPanel";

const PAGE_SIZE = 4;

const STATUS_OPTIONS = Object.entries(TASK_STATUS_LABELS).map(
  ([value, label]) => ({ value, label }),
);

type ProjectTasksSectionProps = {
  tasks: Task[];
  total: number;
};

export function ProjectTasksSection({
  tasks,
  total,
}: ProjectTasksSectionProps) {
  return (
    <section>
      <h2 className="text-fg text-lg font-bold">Tasks</h2>

      <div className="mt-4">
        <DataPanel
          searchLabel="Search tasks"
          searchPlaceholder="Search tasks…"
          filters={[{ id: "status", label: "Status", options: STATUS_OPTIONS }]}
          shownCount={tasks.length}
          total={total}
          pageSize={PAGE_SIZE}
        >
          <ul>
            {tasks.map((task) => (
              <TaskRow key={task.id} task={task} />
            ))}
          </ul>
        </DataPanel>
      </div>
    </section>
  );
}
