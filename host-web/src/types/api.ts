export type AgentStatus = "online" | "offline";
export type TaskStatus = "pending" | "running" | "success" | "failed";
export type QuickCommandScope = "global" | "agent";

export interface Agent {
  id: string;
  name: string;
  hostname: string;
  os_type: string;
  ip_address: string;
  status: AgentStatus;
  last_seen: string | null;
  created_at: string;
}

export interface Task {
  id: string;
  agent_id: string;
  task_type: string;
  params_json: Record<string, unknown>;
  status: TaskStatus;
  is_dangerous: boolean;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
}

export interface TaskResult {
  id: string;
  task_id: string;
  stdout: string;
  stderr: string;
  exit_code: number;
  success: boolean;
  created_at: string;
}

export interface QuickCommand {
  id: string;
  name: string;
  task_type: string;
  params_json: Record<string, unknown>;
  is_dangerous: boolean;
  scope: QuickCommandScope;
  agent_id: string | null;
  created_at: string;
}

export interface Invite {
  id: number;
  code: string;
  expires_at: string;
  used_at: string | null;
  created_at: string;
}

export interface AuditEvent {
  id: string;
  event_type: string;
  actor: string;
  agent_id: string | null;
  details_json: Record<string, unknown>;
  created_at: string;
}

export interface CreateTaskPayload {
  agent_id: string;
  task_type: string;
  params_json: Record<string, unknown>;
  admin_password?: string;
}

export interface CreateQuickCommandPayload {
  name: string;
  task_type: string;
  params_json: Record<string, unknown>;
  scope: QuickCommandScope;
  agent_id: string | null;
}

export interface UpdateQuickCommandPayload {
  name?: string;
  params_json?: Record<string, unknown>;
  scope?: QuickCommandScope;
  agent_id?: string | null;
}

export interface CreateInvitePayload {
  expires_in_hours: number;
}
