import { useMutation, useQueryClient } from "@tanstack/react-query";
import type { ProjectStatus } from "../types/project";
import { ApiError, apiFetch } from "./client";

export type CreateProjectPayload = {
  name: string;
  description: string | null;
  deadline: string;
  status: ProjectStatus;
};

export type CreatedProjectResponse = {
  id: string;
  name: string;
  description: string | null;
  status: ProjectStatus;
  created_at: string;
  deadline: string;
};

export function createProject(
  payload: CreateProjectPayload,
): Promise<CreatedProjectResponse> {
  return apiFetch<CreatedProjectResponse>("/projects/", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function useCreateProject() {
  const queryClient = useQueryClient();

  return useMutation<CreatedProjectResponse, ApiError, CreateProjectPayload>({
    mutationFn: createProject,
    onSuccess: () => {
      void queryClient.invalidateQueries({ queryKey: ["projects"] });
    },
  });
}
