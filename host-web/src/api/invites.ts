import { apiRequest } from "./client";
import type { CreateInvitePayload, Invite } from "../types/api";

export const supportsInviteList = true;

export function listInvites(token: string, limit = 100) {
  return apiRequest<Invite[]>(`/api/invites?limit=${limit}`, {
    method: "GET",
    token,
  });
}

export function createInvite(token: string, payload: CreateInvitePayload) {
  return apiRequest<Invite>("/api/invites", {
    method: "POST",
    token,
    body: payload,
  });
}
