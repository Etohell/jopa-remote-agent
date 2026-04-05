SAFE_TASK_TYPES = {
    "system_info",
    "disk_usage",
    "ping_check",
    "service_status",
    "docker_ps",
    "process_list",
    "port_check",
}

DANGEROUS_TASK_TYPES = {
    "custom_command",
    "run_script",
}

ALL_TASK_TYPES = SAFE_TASK_TYPES | DANGEROUS_TASK_TYPES

TASK_STATUS_PENDING = "pending"
TASK_STATUS_RUNNING = "running"
TASK_STATUS_SUCCESS = "success"
TASK_STATUS_FAILED = "failed"

TASK_STATUSES = {
    TASK_STATUS_PENDING,
    TASK_STATUS_RUNNING,
    TASK_STATUS_SUCCESS,
    TASK_STATUS_FAILED,
}

AGENT_STATUS_ONLINE = "online"
AGENT_STATUS_OFFLINE = "offline"

AGENT_STATUSES = {
    AGENT_STATUS_ONLINE,
    AGENT_STATUS_OFFLINE,
}

QUICK_COMMAND_SCOPE_GLOBAL = "global"
QUICK_COMMAND_SCOPE_AGENT = "agent"

QUICK_COMMAND_SCOPES = {
    QUICK_COMMAND_SCOPE_GLOBAL,
    QUICK_COMMAND_SCOPE_AGENT,
}
