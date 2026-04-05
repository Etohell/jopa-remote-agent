import { useEffect, useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { createTask } from "../../api/tasks";
import { useHostToken } from "../../hooks/useHostToken";
import { extractErrorMessage } from "../../lib/format";
import type { Agent, QuickCommand } from "../../types/api";
import { Button } from "../ui/Button";
import { Field, fieldClassName } from "../ui/Field";
import { Modal } from "../ui/Modal";
import { Notice } from "../ui/Notice";

export function LaunchQuickCommandModal({
  open,
  quickCommand,
  agents,
  preselectedAgentId,
  onClose,
}: {
  open: boolean;
  quickCommand: QuickCommand | null;
  agents: Agent[];
  preselectedAgentId?: string;
  onClose: () => void;
}) {
  const { token } = useHostToken();
  const queryClient = useQueryClient();
  const [selectedAgentId, setSelectedAgentId] = useState(preselectedAgentId || "");
  const [adminPassword, setAdminPassword] = useState("");

  useEffect(() => {
    setSelectedAgentId(preselectedAgentId || "");
    setAdminPassword("");
  }, [preselectedAgentId, quickCommand?.id]);

  const mutation = useMutation({
    mutationFn: async () => {
      if (!quickCommand) throw new Error("Быстрая команда не найдена");
      const agentId = quickCommand.scope === "agent" ? quickCommand.agent_id : selectedAgentId;
      if (!agentId) throw new Error("Перед запуском выбери агента");
      return createTask(token, {
        agent_id: agentId,
        task_type: quickCommand.task_type,
        params_json: quickCommand.params_json,
        admin_password: quickCommand.is_dangerous ? adminPassword : undefined,
      });
    },
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["tasks"] });
      setAdminPassword("");
      onClose();
    },
  });

  if (!quickCommand) return null;

  return (
    <Modal open={open} title={`Запуск: ${quickCommand.name}`} onClose={onClose}>
      <div className="space-y-4">
        {quickCommand.is_dangerous ? (
          <Notice
            tone="danger"
            title="Опасная быстрая команда"
            description="Эта быстрая команда создаёт опасную backend-задачу. Перед запуском нужен пароль администратора."
          />
        ) : null}

        {quickCommand.scope === "global" ? (
          <Field label="Целевой агент">
            <select
              className={fieldClassName()}
              value={selectedAgentId}
              onChange={(event) => setSelectedAgentId(event.target.value)}
            >
              <option value="">Выбери агента</option>
              {agents.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.name} ({agent.hostname})
                </option>
              ))}
            </select>
          </Field>
        ) : (
          <Notice
            title="Команда привязана к агенту"
            description={`Команда закреплена за агентом ${quickCommand.agent_id}.`}
          />
        )}

        {quickCommand.is_dangerous ? (
          <Field label="Пароль администратора">
            <input
              type="password"
              className={fieldClassName()}
              value={adminPassword}
              onChange={(event) => setAdminPassword(event.target.value)}
              placeholder="Обязателен для опасного запуска"
            />
          </Field>
        ) : null}

        {mutation.isError ? (
          <Notice tone="danger" title="Запуск не удался" description={extractErrorMessage(mutation.error)} />
        ) : null}

        <div className="flex justify-end gap-3">
          <Button variant="ghost" onClick={onClose}>
            Отмена
          </Button>
          <Button disabled={mutation.isPending} onClick={() => mutation.mutate()}>
            {mutation.isPending ? "Запуск..." : "Запустить"}
          </Button>
        </div>
      </div>
    </Modal>
  );
}
