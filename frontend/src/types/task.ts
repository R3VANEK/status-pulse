export type TaskStatus = "todo" | "in_progress" | "done";

export const PROJECT_TASK_PAGE_SIZE = 4;

export type Task = {
  id: string;
  title: string;
  status: TaskStatus;
  assignee: string;
  dueDate: string;
};

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  todo: "To do",
  in_progress: "In progress",
  done: "Done",
};
