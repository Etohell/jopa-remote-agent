import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { listAgents } from "../api/agents";
import { listQuickCommands } from "../api/quickCommands";
import { listTasks } from "../api/tasks";
import { LaunchQuickCommandModal } from "../components/quickCommands/LaunchQuickCommandModal";
import { TaskCreateForm } from "../components/tasks/TaskCreateForm";
import { Badge } from "../components/ui/Badge";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import {
  extractErrorMessage,
  formatAgentStatus,
  formatDate,
  formatScope,
  formatTaskStatus,
  formatTaskType,
  shortId,
} from "../lib/format";
import type { QuickCommand } from "../types/api";

export function AgentDetailsPage() {
  const { agentId = "" } = useParams();
  const { token } = useHostToken();
  const agentsQuery = useQuery({
    queryKey: ["agents", token],
    queryFn: () => listAgents(token),
    refetchInterval: 5_000,
  });
  const tasksQuery = useQuery({
    queryKey: ["tasks", token],
    queryFn: () => listTasks(token),
    refetchInterval: 5_000,
  });
  const quickCommandsQuery = useQuery({ queryKey: ["quick-commands", token], queryFn: () => listQuickCommands(token) });
  const [launchTarget, setLaunchTarget] = useState<QuickCommand | null>(null);

  const agents = agentsQuery.data ?? [];
  const tasks = tasksQuery.data ?? [];
  const quickCommands = quickCommandsQuery.data ?? [];
  const agent = agents.find((entry) => entry.id === agentId);
  const agentTasks = useMemo(() => tasks.filter((task) => task.agent_id === agentId).slice(0, 10), [agentId, tasks]);
  const agentQuickCommands = useMemo(
    () => quickCommands.filter((command) => command.scope === "global" || command.agent_id === agentId),
    [agentId, quickCommands],
  );

  if (agentsQuery.isLoading || tasksQuery.isLoading || quickCommandsQuery.isLoading) {
    return <LoadingState title="Загрузка агента..." />;
  }

  if (agentsQuery.isError || tasksQuery.isError || quickCommandsQuery.isError) {
    return (
      <ErrorState
        title="Не удалось загрузить данные агента"
        description={extractErrorMessage(agentsQuery.error ?? tasksQuery.error ?? quickCommandsQuery.error)}
      />
    );
  }

  if (!agent) {
    return <EmptyState title="Агент не найден" description="Запрошенный агент отсутствует в текущих данных." />;
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title={agent.name}
        description={`Машина ${agent.hostname} на ${agent.os_type}. Здесь можно посмотреть последние задачи и запустить действия для конкретного агента.`}
        actions={
          <Link className="text-sm font-semibold text-emerald-700" to="/agents">
            Назад
          </Link>
        }
      />

      <div className="grid gap-4 xl:grid-cols-[0.95fr_1.05fr]">
        <Card>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-950">Информация об агенте</h2>
            <Badge label={formatAgentStatus(agent.status)} tone={agent.status === "online" ? "success" : "neutral"} />
          </div>
          <dl className="mt-4 grid gap-4 text-sm sm:grid-cols-2">
            <Info label="Хост" value={agent.hostname} />
            <Info label="ОС" value={agent.os_type} />
            <Info label="IP-адрес" value={agent.ip_address} />
            <Info label="Последняя связь" value={formatDate(agent.last_seen)} />
            <Info label="Создан" value={formatDate(agent.created_at)} />
            <Info label="ID агента" value={agent.id} />
          </dl>
        </Card>

        <Card>
          <h2 className="text-lg font-bold text-slate-950">Новая задача</h2>
          <div className="mt-4">
            <TaskCreateForm agents={agents} initialAgentId={agent.id} />
          </div>
        </Card>
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.1fr_0.9fr]">
        <Card>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-950">Последние задачи</h2>
            <Link className="text-sm font-semibold text-emerald-700" to="/tasks">
              Вся история
            </Link>
          </div>
          {agentTasks.length === 0 ? (
            <div className="mt-4">
              <EmptyState title="Задач пока нет" description="Запусти команду, чтобы создать первую запись выполнения для этого агента." />
            </div>
          ) : (
            <div className="mt-4 max-h-[430px] space-y-2.5 overflow-auto pr-1">
              {agentTasks.map((task) => (
                <Link
                  key={task.id}
                  to={`/tasks/${task.id}`}
                  className="flex items-center justify-between rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 transition hover:border-emerald-300"
                >
                  <div>
                    <p className="font-semibold text-slate-900">{formatTaskType(task.task_type)}</p>
                    <p className="mt-1 text-xs text-slate-500">
                      {shortId(task.id)} - {formatDate(task.created_at)}
                    </p>
                  </div>
                  <Badge
                    label={formatTaskStatus(task.status)}
                    tone={task.status === "failed" ? "danger" : task.status === "running" ? "warning" : task.status === "success" ? "success" : "neutral"}
                  />
                </Link>
              ))}
            </div>
          )}
        </Card>

        <Card>
          <h2 className="text-lg font-bold text-slate-950">Быстрые команды</h2>
          {agentQuickCommands.length === 0 ? (
            <div className="mt-4">
              <EmptyState title="Быстрых команд нет" description="Создай переиспользуемый шаблон команды, чтобы запускать его прямо отсюда." />
            </div>
          ) : (
            <div className="mt-4 max-h-[430px] space-y-2.5 overflow-auto pr-1">
              {agentQuickCommands.map((command) => (
                <div key={command.id} className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-4">
                  <div className="flex items-center justify-between gap-3">
                    <div>
                      <p className="font-semibold text-slate-900">{command.name}</p>
                      <p className="mt-1 text-xs text-slate-500">
                        {formatTaskType(command.task_type)} - {formatScope(command.scope)}
                      </p>
                    </div>
                    <button className="text-sm font-semibold text-emerald-700" onClick={() => setLaunchTarget(command)}>
                      Запуск
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
        </Card>
      </div>

      <LaunchQuickCommandModal
        open={Boolean(launchTarget)}
        quickCommand={launchTarget}
        agents={agents}
        preselectedAgentId={agent.id}
        onClose={() => setLaunchTarget(null)}
      />
    </div>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-slate-50 p-4">
      <dt className="text-xs uppercase tracking-[0.2em] text-slate-500">{label}</dt>
      <dd className="mt-2 break-all text-sm font-semibold text-slate-900">{value}</dd>
    </div>
  );
}
