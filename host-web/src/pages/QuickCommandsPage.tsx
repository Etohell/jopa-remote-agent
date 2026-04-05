import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import { listAgents } from "../api/agents";
import { deleteQuickCommand, listQuickCommands } from "../api/quickCommands";
import { LaunchQuickCommandModal } from "../components/quickCommands/LaunchQuickCommandModal";
import { QuickCommandForm } from "../components/quickCommands/QuickCommandForm";
import { Badge } from "../components/ui/Badge";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { Modal } from "../components/ui/Modal";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatDate, formatScope, formatTaskType } from "../lib/format";
import type { QuickCommand } from "../types/api";

export function QuickCommandsPage() {
  const { token } = useHostToken();
  const queryClient = useQueryClient();
  const [searchParams] = useSearchParams();
  const agentFilter = searchParams.get("agentId");
  const agentsQuery = useQuery({ queryKey: ["agents", token], queryFn: () => listAgents(token) });
  const quickCommandsQuery = useQuery({ queryKey: ["quick-commands", token], queryFn: () => listQuickCommands(token) });
  const [isCreateOpen, setCreateOpen] = useState(false);
  const [editTarget, setEditTarget] = useState<QuickCommand | null>(null);
  const [launchTarget, setLaunchTarget] = useState<QuickCommand | null>(null);

  const deleteMutation = useMutation({
    mutationFn: (quickCommandId: string) => deleteQuickCommand(token, quickCommandId),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["quick-commands"] });
    },
  });

  const agents = agentsQuery.data ?? [];
  const quickCommands = useMemo(() => {
    const items = quickCommandsQuery.data ?? [];
    if (!agentFilter) return items;
    return items.filter((item) => item.scope === "global" || item.agent_id === agentFilter);
  }, [agentFilter, quickCommandsQuery.data]);

  if (agentsQuery.isLoading || quickCommandsQuery.isLoading) {
    return <LoadingState title="Загрузка быстрых команд..." />;
  }

  if (agentsQuery.isError || quickCommandsQuery.isError) {
    return (
      <ErrorState
        title="Не удалось загрузить быстрые команды"
        description={extractErrorMessage(quickCommandsQuery.error ?? agentsQuery.error)}
      />
    );
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Быстрые команды"
        description="Переиспользуемые шаблоны для типовых действий. Это не история выполнения, а сохранённые пресеты запуска."
        actions={<Button onClick={() => setCreateOpen(true)}>Новая команда</Button>}
      />

      <Card className="overflow-hidden p-0">
        {quickCommands.length === 0 ? (
          <div className="p-6">
            <EmptyState title="Быстрых команд пока нет" description="Сохрани шаблон команды, чтобы ускорить повторные запуски." />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-[0.2em] text-slate-500">
                <tr>
                  <th className="px-5 py-4">Название</th>
                  <th className="px-5 py-4">Тип задачи</th>
                  <th className="px-5 py-4">Риск</th>
                  <th className="px-5 py-4">Область</th>
                  <th className="px-5 py-4">Агент</th>
                  <th className="px-5 py-4">Создана</th>
                  <th className="px-5 py-4">Действия</th>
                </tr>
              </thead>
              <tbody>
                {quickCommands.map((command) => (
                  <tr key={command.id} className="border-t border-slate-100">
                    <td className="px-5 py-4 font-semibold text-slate-900">{command.name}</td>
                    <td className="px-5 py-4 text-slate-600">{formatTaskType(command.task_type)}</td>
                    <td className="px-5 py-4">
                      <Badge label={command.is_dangerous ? "Опасная" : "Безопасная"} tone={command.is_dangerous ? "danger" : "safe"} />
                    </td>
                    <td className="px-5 py-4 text-slate-600">{formatScope(command.scope)}</td>
                    <td className="px-5 py-4 text-slate-600">
                      {agents.find((agent) => agent.id === command.agent_id)?.name ?? command.agent_id ?? "-"}
                    </td>
                    <td className="px-5 py-4 text-slate-600">{formatDate(command.created_at)}</td>
                    <td className="px-5 py-4">
                      <div className="flex flex-wrap gap-3">
                        <button className="font-semibold text-emerald-700" onClick={() => setLaunchTarget(command)}>
                          Запуск
                        </button>
                        <button className="font-semibold text-slate-700" onClick={() => setEditTarget(command)}>
                          Изменить
                        </button>
                        <button
                          className="font-semibold text-rose-700"
                          onClick={() => deleteMutation.mutate(command.id)}
                          disabled={deleteMutation.isPending}
                        >
                          Удалить
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Modal open={isCreateOpen} title="Новая быстрая команда" onClose={() => setCreateOpen(false)}>
        <QuickCommandForm agents={agents} onSaved={() => setCreateOpen(false)} />
      </Modal>

      <Modal open={Boolean(editTarget)} title="Изменить быструю команду" onClose={() => setEditTarget(null)}>
        {editTarget ? <QuickCommandForm agents={agents} quickCommand={editTarget} onSaved={() => setEditTarget(null)} /> : null}
      </Modal>

      <LaunchQuickCommandModal
        open={Boolean(launchTarget)}
        quickCommand={launchTarget}
        agents={agents}
        preselectedAgentId={agentFilter || undefined}
        onClose={() => setLaunchTarget(null)}
      />
    </div>
  );
}
