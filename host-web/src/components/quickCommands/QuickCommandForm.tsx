import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createQuickCommand, updateQuickCommand } from "../../api/quickCommands";
import { useHostToken } from "../../hooks/useHostToken";
import { ALL_TASK_TYPES, DANGEROUS_TASK_TYPES, TASK_LABELS } from "../../lib/constants";
import { cn, extractErrorMessage } from "../../lib/format";
import type { Agent, CreateQuickCommandPayload, QuickCommand, UpdateQuickCommandPayload } from "../../types/api";
import { Button } from "../ui/Button";
import { Field, fieldClassName } from "../ui/Field";
import { Notice } from "../ui/Notice";

export function QuickCommandForm({
  agents,
  quickCommand,
  onSaved,
}: {
  agents: Agent[];
  quickCommand?: QuickCommand;
  onSaved?: () => void;
}) {
  const { token } = useHostToken();
  const queryClient = useQueryClient();
  const isEditMode = Boolean(quickCommand);
  const [name, setName] = useState(quickCommand?.name ?? "");
  const [taskType, setTaskType] = useState(quickCommand?.task_type ?? "system_info");
  const [scope, setScope] = useState<"global" | "agent">(quickCommand?.scope ?? "global");
  const [agentId, setAgentId] = useState(quickCommand?.agent_id ?? "");
  const [paramsJson, setParamsJson] = useState(JSON.stringify(quickCommand?.params_json ?? {}, null, 2));
  const [localError, setLocalError] = useState("");

  const mutation = useMutation({
    mutationFn: (payload: CreateQuickCommandPayload | UpdateQuickCommandPayload) => {
      if (quickCommand) {
        return updateQuickCommand(token, quickCommand.id, payload);
      }
      return createQuickCommand(token, payload as CreateQuickCommandPayload);
    },
    onSuccess: async () => {
      if (!quickCommand) {
        setName("");
        setTaskType("system_info");
        setScope("global");
        setAgentId("");
        setParamsJson("{}");
      }
      setLocalError("");
      await queryClient.invalidateQueries({ queryKey: ["quick-commands"] });
      onSaved?.();
    },
  });

  const isDangerous = DANGEROUS_TASK_TYPES.includes(taskType as (typeof DANGEROUS_TASK_TYPES)[number]);

  function handleSubmit() {
    let parsedParams: Record<string, unknown> = {};
    try {
      parsedParams = JSON.parse(paramsJson);
    } catch {
      setLocalError("Некорректный JSON в params_json");
      return;
    }

    setLocalError("");

    if (quickCommand) {
      mutation.mutate({
        name,
        params_json: parsedParams,
        scope,
        agent_id: scope === "agent" ? agentId : null,
      });
      return;
    }

    mutation.mutate({
      name,
      task_type: taskType,
      params_json: parsedParams,
      scope,
      agent_id: scope === "agent" ? agentId : null,
    });
  }

  return (
    <div className="space-y-4">
      {isDangerous ? (
        <Notice
          tone="warning"
          title="Опасный шаблон"
          description="Опасные быстрые команды сохраняют шаблон для произвольной команды или скрипта. При запуске всё равно потребуется пароль администратора."
        />
      ) : null}

      <div className="grid gap-4 md:grid-cols-2">
        <Field label="Название">
          <input className={fieldClassName()} value={name} onChange={(e) => setName(e.target.value)} />
        </Field>
        <Field label="Тип задачи" hint={isEditMode ? "Для существующей команды тип задачи не меняется." : undefined}>
          <select
            className={cn(fieldClassName(), isEditMode && "cursor-not-allowed bg-slate-100 text-slate-500")}
            value={taskType}
            onChange={(e) => setTaskType(e.target.value)}
            disabled={isEditMode}
          >
            {ALL_TASK_TYPES.map((type) => (
              <option key={type} value={type}>
                {TASK_LABELS[type]}
              </option>
            ))}
          </select>
        </Field>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        <Field label="Область действия">
          <select className={fieldClassName()} value={scope} onChange={(e) => setScope(e.target.value as "global" | "agent")}>
            <option value="global">Глобальная</option>
            <option value="agent">Для агента</option>
          </select>
        </Field>
        {scope === "agent" ? (
          <Field label="Целевой агент">
            <select className={fieldClassName()} value={agentId} onChange={(e) => setAgentId(e.target.value)}>
              <option value="">Выбери агента</option>
              {agents.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.name} ({agent.hostname})
                </option>
              ))}
            </select>
          </Field>
        ) : null}
      </div>

      <Field label="params_json">
        <textarea
          className={`${fieldClassName()} min-h-36 font-mono text-xs`}
          value={paramsJson}
          onChange={(e) => setParamsJson(e.target.value)}
        />
      </Field>

      {localError ? (
        <Notice
          tone="danger"
          title={isEditMode ? "Не удалось обновить быструю команду" : "Не удалось создать быструю команду"}
          description={localError}
        />
      ) : null}
      {mutation.isError ? (
        <Notice
          tone="danger"
          title={isEditMode ? "Не удалось обновить быструю команду" : "Не удалось создать быструю команду"}
          description={extractErrorMessage(mutation.error)}
        />
      ) : null}

      <div className="flex justify-end">
        <Button disabled={!name.trim() || (scope === "agent" && !agentId) || mutation.isPending} onClick={handleSubmit}>
          {mutation.isPending ? "Сохранение..." : isEditMode ? "Обновить команду" : "Сохранить команду"}
        </Button>
      </div>
    </div>
  );
}
