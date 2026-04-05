import { useMemo, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createTask } from "../../api/tasks";
import { useHostToken } from "../../hooks/useHostToken";
import { DANGEROUS_TASK_TYPES, SAFE_TASK_TYPES, TASK_LABELS } from "../../lib/constants";
import { extractErrorMessage } from "../../lib/format";
import type { Agent, CreateTaskPayload } from "../../types/api";
import { Button } from "../ui/Button";
import { Field, fieldClassName } from "../ui/Field";
import { Notice } from "../ui/Notice";

function buildParams(taskType: string, values: Record<string, string | boolean>) {
  switch (taskType) {
    case "system_info":
      return {};
    case "disk_usage":
      return values.path ? { path: values.path } : {};
    case "ping_check":
      return { host: values.host || "" };
    case "service_status":
      return { service_name: values.service_name || "" };
    case "docker_ps":
      return { all: Boolean(values.all) };
    case "process_list":
      return values.limit ? { limit: Number(values.limit) } : {};
    case "port_check":
      return { host: values.host || "", port: Number(values.port || 0) };
    case "custom_command":
      return { command: values.command || "" };
    case "run_script":
      return { script: values.script || "", extension: values.extension || "" };
    default:
      return {};
  }
}

export function TaskCreateForm({
  agents,
  initialAgentId,
  initialTaskType = "system_info",
  mode = "all",
  onSuccess,
}: {
  agents: Agent[];
  initialAgentId?: string;
  initialTaskType?: string;
  mode?: "all" | "safe" | "dangerous";
  onSuccess?: () => void;
}) {
  const { token } = useHostToken();
  const queryClient = useQueryClient();
  const allowedTaskTypes = useMemo(() => {
    if (mode === "safe") return [...SAFE_TASK_TYPES];
    if (mode === "dangerous") return [...DANGEROUS_TASK_TYPES];
    return [...SAFE_TASK_TYPES, ...DANGEROUS_TASK_TYPES];
  }, [mode]);

  const [agentId, setAgentId] = useState(initialAgentId || agents[0]?.id || "");
  const [taskType, setTaskType] = useState(initialTaskType);
  const [adminPassword, setAdminPassword] = useState("");
  const [values, setValues] = useState<Record<string, string | boolean>>({
    path: "",
    host: "",
    port: "",
    service_name: "",
    limit: "",
    command: "",
    script: "",
    extension: ".sh",
    all: false,
  });

  const mutation = useMutation({
    mutationFn: (payload: CreateTaskPayload) => createTask(token, payload),
    onSuccess: async () => {
      setAdminPassword("");
      await Promise.all([
        queryClient.invalidateQueries({ queryKey: ["tasks"] }),
        queryClient.invalidateQueries({ queryKey: ["agents"] }),
      ]);
      onSuccess?.();
    },
  });

  const isDangerous = DANGEROUS_TASK_TYPES.includes(taskType as (typeof DANGEROUS_TASK_TYPES)[number]);

  function submit() {
    mutation.mutate({
      agent_id: agentId,
      task_type: taskType,
      params_json: buildParams(taskType, values),
      admin_password: isDangerous ? adminPassword : undefined,
    });
  }

  return (
    <div className="space-y-4">
      {isDangerous ? (
        <Notice
          tone="danger"
          title="Опасное действие"
          description="Эта задача выполнит произвольную команду или скрипт на целевой машине. Backend потребует пароль администратора."
        />
      ) : null}

      <div className="grid gap-4 md:grid-cols-2">
        <Field label="Целевой агент">
          <select className={fieldClassName()} value={agentId} onChange={(e) => setAgentId(e.target.value)}>
            {agents.map((agent) => (
              <option key={agent.id} value={agent.id}>
                {agent.name} ({agent.hostname})
              </option>
            ))}
          </select>
        </Field>

        <Field label="Тип задачи">
          <select className={fieldClassName()} value={taskType} onChange={(e) => setTaskType(e.target.value)}>
            {allowedTaskTypes.map((type) => (
              <option key={type} value={type}>
                {TASK_LABELS[type]}
              </option>
            ))}
          </select>
        </Field>
      </div>

      {taskType === "disk_usage" ? (
        <Field label="Путь" hint="Необязательно">
          <input
            className={fieldClassName()}
            value={String(values.path ?? "")}
            onChange={(e) => setValues((prev) => ({ ...prev, path: e.target.value }))}
            placeholder="/"
          />
        </Field>
      ) : null}

      {taskType === "ping_check" ? (
        <Field label="Хост">
          <input
            className={fieldClassName()}
            value={String(values.host ?? "")}
            onChange={(e) => setValues((prev) => ({ ...prev, host: e.target.value }))}
            placeholder="8.8.8.8"
          />
        </Field>
      ) : null}

      {taskType === "service_status" ? (
        <Field label="Имя сервиса">
          <input
            className={fieldClassName()}
            value={String(values.service_name ?? "")}
            onChange={(e) => setValues((prev) => ({ ...prev, service_name: e.target.value }))}
            placeholder="nginx"
          />
        </Field>
      ) : null}

      {taskType === "docker_ps" ? (
        <label className="flex items-center gap-3 rounded-2xl border border-slate-200 bg-white px-4 py-3 text-sm">
          <input
            type="checkbox"
            checked={Boolean(values.all)}
            onChange={(e) => setValues((prev) => ({ ...prev, all: e.target.checked }))}
          />
          Показывать остановленные контейнеры
        </label>
      ) : null}

      {taskType === "process_list" ? (
        <Field label="Лимит" hint="Необязательно">
          <input
            className={fieldClassName()}
            value={String(values.limit ?? "")}
            onChange={(e) => setValues((prev) => ({ ...prev, limit: e.target.value }))}
            placeholder="50"
          />
        </Field>
      ) : null}

      {taskType === "port_check" ? (
        <div className="grid gap-4 md:grid-cols-2">
          <Field label="Хост">
            <input
              className={fieldClassName()}
              value={String(values.host ?? "")}
              onChange={(e) => setValues((prev) => ({ ...prev, host: e.target.value }))}
              placeholder="localhost"
            />
          </Field>
          <Field label="Порт">
            <input
              className={fieldClassName()}
              value={String(values.port ?? "")}
              onChange={(e) => setValues((prev) => ({ ...prev, port: e.target.value }))}
              placeholder="5432"
            />
          </Field>
        </div>
      ) : null}

      {taskType === "custom_command" ? (
        <Field label="Команда">
          <textarea
            className={`${fieldClassName()} min-h-28`}
            value={String(values.command ?? "")}
            onChange={(e) => setValues((prev) => ({ ...prev, command: e.target.value }))}
            placeholder="whoami && uname -a"
          />
        </Field>
      ) : null}

      {taskType === "run_script" ? (
        <div className="space-y-4">
          <Field label="Скрипт">
            <textarea
              className={`${fieldClassName()} min-h-40`}
              value={String(values.script ?? "")}
              onChange={(e) => setValues((prev) => ({ ...prev, script: e.target.value }))}
              placeholder={"#!/bin/sh\necho hello"}
            />
          </Field>
          <Field label="Расширение" hint="Необязательно">
            <input
              className={fieldClassName()}
              value={String(values.extension ?? "")}
              onChange={(e) => setValues((prev) => ({ ...prev, extension: e.target.value }))}
              placeholder=".sh"
            />
          </Field>
        </div>
      ) : null}

      {isDangerous ? (
        <Field label="Пароль администратора">
          <input
            type="password"
            className={fieldClassName()}
            value={adminPassword}
            onChange={(e) => setAdminPassword(e.target.value)}
            placeholder="Обязателен для опасных задач"
          />
        </Field>
      ) : null}

      {mutation.isError ? (
        <Notice tone="danger" title="Не удалось создать задачу" description={extractErrorMessage(mutation.error)} />
      ) : null}

      <div className="flex justify-end">
        <Button disabled={!agentId || mutation.isPending} onClick={submit}>
          {mutation.isPending ? "Отправка..." : "Создать задачу"}
        </Button>
      </div>
    </div>
  );
}
