import { apiRequest } from "./client";
import type { AuditEvent } from "../types/api";

export const supportsAuditList = true;

export interface AuditListParams {
  limit?: number;
  event_type?: string;
  agent_id?: string;
}

export function listAuditEvents(token: string, params: AuditListParams = {}) {
  const search = new URLSearchParams();
  if (params.limit) search.set("limit", String(params.limit));
  if (params.event_type) search.set("event_type", params.event_type);
  if (params.agent_id) search.set("agent_id", params.agent_id);

  const suffix = search.toString();
  return apiRequest<AuditEvent[]>(`/api/audit${suffix ? `?${suffix}` : ""}`, {
    method: "GET",
    token,
  });
}
