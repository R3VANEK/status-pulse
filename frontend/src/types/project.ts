export type ProjectStatus = "planned" | "in_progress" | "completed";

export type Project = {
  id: string;
  code: string;
  name: string;
  category: string;
  status: ProjectStatus;
  team: string[];
  tasksDone: number;
  tasksTotal: number;
};

export const PROJECT_STATUS_LABELS: Record<ProjectStatus, string> = {
  planned: "Planned",
  in_progress: "In progress",
  completed: "Completed",
};

export type NewProjectInput = {
  name: string;
  description: string;
  deadline: string;
  status: ProjectStatus;
};

export type ProjectFile = {
  id: string;
  name: string;
  sizeBytes: number;
};
