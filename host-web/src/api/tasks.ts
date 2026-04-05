import { apiRequest } from "./client";
import type { CreateTaskPayload, Task, TaskResult } from "../types/api";

export function listTasks(token: string) {
  return apiRequest<Task[]>("/api/tasks", {
    method: "GET",
    token,
  });
}

export function createTask(token: string, payload: CreateTaskPayload) {
  return apiRequest<Task>("/api/tasks", {
    method: "POST",
    token,
    body: payload,
  });
}

export function getTask(token: string, taskId: string) {
  return apiRequest<Task>(`/api/tasks/${taskId}`, {
    method: "GET",
    token,
  });
}

export function getTaskResult(token: string, taskId: string) {
  return apiRequest<TaskResult>(`/api/tasks/${taskId}/result`, {
    method: "GET",
    token,
  });
}
