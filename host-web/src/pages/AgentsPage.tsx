import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { listAgents } from "../api/agents";
import { Badge } from "../components/ui/Badge";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { Modal } from "../components/ui/Modal";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { TaskCreateForm } from "../components/tasks/TaskCreateForm";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatAgentStatus, formatDate } from "../lib/format";
import type { Agent } from "../types/api";

export function AgentsPage() {
  const { token } = useHostToken();
  const agentsQuery = useQuery({
    queryKey: ["agents", token],
    queryFn: () => listAgents(token),
    refetchInterval: 5_000,
  });
  const [selectedAgent, setSelectedAgent] = useState<Agent | null>(null);

  const agents = useMemo(() => agentsQuery.data ?? [], [agentsQuery.data]);

  if (agentsQuery.isLoading) {
    return <LoadingState title="Загрузка агентов..." />;
  }

  if (agentsQuery.isError) {
    return <ErrorState title="Не удалось загрузить агентов" description={extractErrorMessage(agentsQuery.error)} />;
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Агенты"
        description="Зарегистрированные машины. Открой агента, чтобы посмотреть активность и запустить задачи в его контексте."
      />

      <Card className="overflow-hidden p-0">
        {agents.length === 0 ? (
          <div className="p-6">
            <EmptyState title="Агенты не зарегистрированы" description="Создай инвайт, установи агент и зарегистрируй машину." />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-[0.2em] text-slate-500">
                <tr>
                  <th className="px-5 py-4">Имя</th>
                  <th className="px-5 py-4">Хост</th>
                  <th className="px-5 py-4">ОС</th>
                  <th className="px-5 py-4">IP</th>
                  <th className="px-5 py-4">Статус</th>
                  <th className="px-5 py-4">Последняя связь</th>
                  <th className="px-5 py-4">Создан</th>
                  <th className="px-5 py-4">Действия</th>
                </tr>
              </thead>
              <tbody>
                {agents.map((agent) => (
                  <tr key={agent.id} className="border-t border-slate-100">
                    <td className="px-5 py-4 font-semibold text-slate-900">{agent.name}</td>
                    <td className="px-5 py-4 text-slate-600">{agent.hostname}</td>
                    <td className="px-5 py-4 text-slate-600">{agent.os_type}</td>
                    <td className="px-5 py-4 text-slate-600">{agent.ip_address}</td>
                    <td className="px-5 py-4">
                      <Badge label={formatAgentStatus(agent.status)} tone={agent.status === "online" ? "success" : "neutral"} />
                    </td>
                    <td className="px-5 py-4 text-slate-600">{formatDate(agent.last_seen)}</td>
                    <td className="px-5 py-4 text-slate-600">{formatDate(agent.created_at)}</td>
                    <td className="px-5 py-4">
                      <div className="flex flex-wrap gap-3">
                        <Link className="text-sm font-semibold text-emerald-700" to={`/agents/${agent.id}`}>
                          Подробнее
                        </Link>
                        <button className="text-sm font-semibold text-slate-700" onClick={() => setSelectedAgent(agent)}>
                          Создать задачу
                        </button>
                        <Link className="text-sm font-semibold text-slate-700" to={`/quick-commands?agentId=${agent.id}`}>
                          Быстрые команды
                        </Link>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>

      <Modal
        open={Boolean(selectedAgent)}
        title={selectedAgent ? `Новая задача для ${selectedAgent.name}` : "Новая задача"}
        onClose={() => setSelectedAgent(null)}
      >
        {selectedAgent ? (
          <TaskCreateForm agents={agents} initialAgentId={selectedAgent.id} onSuccess={() => setSelectedAgent(null)} />
        ) : null}
      </Modal>
    </div>
  );
}
