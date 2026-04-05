export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const STORAGE_KEYS = {
  hostToken: "host-web:host-token",
};

export const SAFE_TASK_TYPES = [
  "system_info",
  "disk_usage",
  "ping_check",
  "service_status",
  "docker_ps",
  "process_list",
  "port_check",
] as const;

export const DANGEROUS_TASK_TYPES = ["custom_command", "run_script"] as const;

export const ALL_TASK_TYPES = [...SAFE_TASK_TYPES, ...DANGEROUS_TASK_TYPES] as const;

export type KnownTaskType = (typeof ALL_TASK_TYPES)[number];

export const TASK_LABELS: Record<KnownTaskType, string> = {
  system_info: "Системная информация",
  disk_usage: "Использование диска",
  ping_check: "Проверка ping",
  service_status: "Статус сервиса",
  docker_ps: "Контейнеры Docker",
  process_list: "Список процессов",
  port_check: "Проверка порта",
  custom_command: "Произвольная команда",
  run_script: "Запуск скрипта",
};
