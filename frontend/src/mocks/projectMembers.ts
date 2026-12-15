import type { ProjectMember } from "../types/projectMember";

export const MOCK_PROJECT_MEMBERS: ProjectMember[] = [
  {
    id: "john-doe",
    name: "John Doe",
    email: "john.doe@example.com",
    initials: "JD",
    role: "supervisor",
    isCurrentUser: true,
  },
  {
    id: "jane-doe",
    name: "Jane Doe",
    email: "jane.doe@example.com",
    initials: "JD",
    role: "student",
    isCurrentUser: false,
  },
  {
    id: "alex-green",
    name: "Alex Green",
    email: "alex.green@example.com",
    initials: "AG",
    role: "student",
    isCurrentUser: false,
  },
  {
    id: "maya-white",
    name: "Maya White",
    email: "maya.white@example.com",
    initials: "MW",
    role: "student",
    isCurrentUser: false,
  },
];
