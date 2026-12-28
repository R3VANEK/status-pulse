import type { ProjectDetails, ProjectStatus } from "../types/project";
import type { Task, TaskStatus } from "../types/task";
import { authenticatedRequest } from "./auth";

type ProjectDetailsResponse = {
  name: string;
  description: string | null;
  status: ProjectStatus;
  attachments: { id: string; name: string; size: number }[];
  members: { first_name: string; last_name: string }[];
  completed_tasks: number;
  total_tasks: number;
};

type ProjectTaskResponse = {
  id: string;
  name: string;
  status: "planned" | "in_progress" | "completed";
  deadline: string;
  assigned_to_name: string | null;
};

type ProjectTaskListResponse = {
  total_count: number;
  data: ProjectTaskResponse[];
};

const TASK_STATUS_MAP: Record<ProjectTaskResponse["status"], TaskStatus> = {
  planned: "todo",
  in_progress: "in_progress",
  completed: "done",
};

const TASK_STATUS_API_MAP: Record<TaskStatus, ProjectTaskResponse["status"]> = {
  todo: "planned",
  in_progress: "in_progress",
  done: "completed",
};

function getInitials(name: string | null): string {
  if (!name) return "—";

  const initials = name
    .split(/\s+/)
    .filter(Boolean)
    .map((part) => part[0]?.toLocaleUpperCase())
    .join("")
    .slice(0, 2);

  return initials || "—";
}

export async function fetchProjectDetails(
  projectId: string,
): Promise<ProjectDetails> {
  const response = await authenticatedRequest<ProjectDetailsResponse>({
    url: `/projects/${projectId}`,
  });

  return {
    name: response.data.name,
    description: response.data.description,
    status: response.data.status,
    members: response.data.members.map((member) => ({
      firstName: member.first_name,
      lastName: member.last_name,
    })),
    completedTasks: response.data.completed_tasks,
    totalTasks: response.data.total_tasks,
    attachments: response.data.attachments.map((attachment) => ({
      id: attachment.id,
      name: attachment.name,
      sizeBytes: attachment.size,
    })),
  };
}

export async function fetchProjectTasks(
  projectId: string,
  offset = 0,
  limit = 4,
  search = "",
  status?: TaskStatus,
): Promise<{ tasks: Task[]; total: number }> {
  const params = new URLSearchParams({
    project_id: projectId,
    offset: String(offset),
    limit: String(limit),
  });
  if (search.trim()) params.set("search", search.trim());
  if (status) params.set("statuses", TASK_STATUS_API_MAP[status]);

  const response = await authenticatedRequest<ProjectTaskListResponse>({
    url: `/projects/tasks?${params.toString()}`,
  });

  return {
    tasks: response.data.data.map((task) => ({
      id: task.id,
      title: task.name,
      status: TASK_STATUS_MAP[task.status],
      assignee: getInitials(task.assigned_to_name),
      dueDate: task.deadline,
    })),
    total: response.data.total_count,
  };
}
