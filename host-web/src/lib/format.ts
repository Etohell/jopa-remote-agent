import { ApiError } from "../api/client";
import { TASK_LABELS, type KnownTaskType } from "./constants";

export function cn(...values: Array<string | false | null | undefined>) {
  return values.filter(Boolean).join(" ");
}

export function formatDate(value?: string | null) {
  if (!value) return "-";
  try {
    return new Intl.DateTimeFormat("ru-RU", {
      dateStyle: "medium",
      timeStyle: "short",
    }).format(new Date(value));
  } catch {
    return value;
  }
}

export function shortId(value: string) {
  return `${value.slice(0, 8)}...`;
}

export function formatTaskType(value: string) {
  return TASK_LABELS[value as KnownTaskType] ?? value;
}

export function formatAgentStatus(value: string) {
  return value === "online" ? "В сети" : value === "offline" ? "Не в сети" : value;
}

export function formatTaskStatus(value: string) {
  return {
    pending: "Ожидает",
    running: "Выполняется",
    success: "Успешно",
    failed: "Ошибка",
  }[value] ?? value;
}

export function formatRisk(isDangerous: boolean) {
  return isDangerous ? "Опасная" : "Безопасная";
}

export function formatScope(value: string) {
  return value === "global" ? "Глобальная" : value === "agent" ? "Для агента" : value;
}

export function prettyJson(value: unknown) {
  try {
    return JSON.stringify(value, null, 2);
  } catch {
    return String(value);
  }
}

export function extractErrorMessage(error: unknown) {
  if (error instanceof ApiError) {
    if (error.status === 0) {
      return "Не удалось подключиться к серверу. Проверь, что backend запущен и доступен из браузера.";
    }
    if (error.status === 401 || error.status === 403) {
      return "Токен хоста недействителен или не подходит для этого backend.";
    }
    return error.message;
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Что-то пошло не так";
}
