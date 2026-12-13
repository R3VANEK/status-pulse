import type { Task } from "../types/task";

export const MOCK_TASKS: Task[] = [
  {
    id: "1",
    title: "Zaprojektować widoki UI",
    status: "in_progress",
    assignee: "ŁC",
    dueDate: "2026-11-12",
  },
  {
    id: "2",
    title: "Przygotować API projektów",
    status: "todo",
    assignee: "AK",
    dueDate: "2026-11-14",
  },
  {
    id: "3",
    title: "Dodać uwierzytelnianie",
    status: "todo",
    assignee: "MW",
    dueDate: "2026-11-18",
  },
  {
    id: "4",
    title: "Utworzyć repozytorium",
    status: "done",
    assignee: "AK",
    dueDate: "2026-11-04",
  },
];

export const MOCK_TASKS_TOTAL = 24;
