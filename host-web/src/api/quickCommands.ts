import { apiRequest } from "./client";
import type { CreateQuickCommandPayload, QuickCommand, UpdateQuickCommandPayload } from "../types/api";

export function listQuickCommands(token: string) {
  return apiRequest<QuickCommand[]>("/api/quick-commands", {
    method: "GET",
    token,
  });
}

export function createQuickCommand(token: string, payload: CreateQuickCommandPayload) {
  return apiRequest<QuickCommand>("/api/quick-commands", {
    method: "POST",
    token,
    body: payload,
  });
}

export function updateQuickCommand(token: string, quickCommandId: string, payload: UpdateQuickCommandPayload) {
  return apiRequest<QuickCommand>(`/api/quick-commands/${quickCommandId}`, {
    method: "PATCH",
    token,
    body: payload,
  });
}

export function deleteQuickCommand(token: string, quickCommandId: string) {
  return apiRequest<null>(`/api/quick-commands/${quickCommandId}`, {
    method: "DELETE",
    token,
  });
}
