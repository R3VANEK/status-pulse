export type ProjectRole = "student" | "supervisor";

export type ProjectMember = {
  id: string;
  name: string;
  email: string;
  initials: string;
  role: ProjectRole;
  isCurrentUser: boolean;
};

export const PROJECT_ROLE_LABELS: Record<ProjectRole, string> = {
  student: "Student",
  supervisor: "Prowadzący",
};
