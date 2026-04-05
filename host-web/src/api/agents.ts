import { apiRequest } from "./client";
import type { Agent } from "../types/api";

export function listAgents(token: string) {
  return apiRequest<Agent[]>("/api/agents", {
    method: "GET",
    token,
  });
}
