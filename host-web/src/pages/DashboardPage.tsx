import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { listAgents } from "../api/agents";
import { listAuditEvents } from "../api/audit";
import { listTasks } from "../api/tasks";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatDate, formatTaskStatus, formatTaskType, shortId } from "../lib/format";

export function DashboardPage() {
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
  const auditQuery = useQuery({
    queryKey: ["dashboard-audit", token],
    queryFn: () => listAuditEvents(token, { limit: 5 }),
    refetchInterval: 10_000,
  });

  const agents = agentsQuery.data ?? [];
  const tasks = tasksQuery.data ?? [];
  const auditEvents = auditQuery.data ?? [];

  if (agentsQuery.isLoading || tasksQuery.isLoading) {
    return <LoadingState title="Загрузка дашборда..." />;
  }

  if (agentsQuery.isError || tasksQuery.isError) {
    return (
      <ErrorState
        title="Не удалось загрузить дашборд"
        description={extractErrorMessage(agentsQuery.error ?? tasksQuery.error)}
      />
    );
  }

  const stats = {
    totalAgents: agents.length,
    onlineAgents: agents.filter((agent) => agent.status === "online").length,
    offlineAgents: agents.filter((agent) => agent.status === "offline").length,
    pendingTasks: tasks.filter((task) => task.status === "pending").length,
    runningTasks: tasks.filter((task) => task.status === "running").length,
    failedTasks: tasks.filter((task) => task.status === "failed").length,
  };

  return (
    <div className="space-y-4">
      <PageHeader title="Дашборд" description="Краткий обзор агентов, задач и последних событий хоста." />

      <div className="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
        <StatCard label="Всего агентов" value={stats.totalAgents} />
        <StatCard label="В сети" value={stats.onlineAgents} accent="text-emerald-700" />
        <StatCard label="Не в сети" value={stats.offlineAgents} accent="text-slate-700" />
        <StatCard label="Ожидают" value={stats.pendingTasks} accent="text-slate-700" />
        <StatCard label="Выполняются" value={stats.runningTasks} accent="text-emerald-700" />
        <StatCard label="Ошибки" value={stats.failedTasks} accent="text-rose-700" />
      </div>

      <div className="grid gap-4 xl:grid-cols-[1.15fr_0.85fr]">
        <Card>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-950">Последние задачи</h2>
            <Link className="text-sm font-semibold text-emerald-700" to="/tasks">
              Открыть
            </Link>
          </div>
          <div className="mt-3 max-h-[420px] overflow-auto pr-1">
            {tasks.length === 0 ? (
              <EmptyState title="Задач пока нет" description="После запуска команд или быстрых команд они появятся здесь." />
            ) : (
              <div className="space-y-2.5">
                {tasks.slice(0, 6).map((task) => (
                  <Link
                    key={task.id}
                    to={`/tasks/${task.id}`}
                    className="block rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 transition hover:border-emerald-300 hover:bg-emerald-50"
                  >
                    <div className="flex items-center justify-between gap-4">
                      <div>
                        <p className="text-sm font-semibold text-slate-900">{formatTaskType(task.task_type)}</p>
                        <p className="mt-1 text-xs text-slate-500">
                          {shortId(task.id)} - {formatDate(task.created_at)}
                        </p>
                      </div>
                      <span className="rounded-full bg-white px-3 py-1 text-xs font-semibold text-slate-700 ring-1 ring-slate-200">
                        {formatTaskStatus(task.status)}
                      </span>
                    </div>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </Card>

        <Card>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-950">Последние события аудита</h2>
            <Link className="text-sm font-semibold text-emerald-700" to="/audit">
              Открыть
            </Link>
          </div>
          <div className="mt-3 max-h-[420px] overflow-auto pr-1">
            {auditQuery.isError ? (
              <EmptyState title="Аудит временно недоступен" description={extractErrorMessage(auditQuery.error)} />
            ) : auditQuery.isLoading ? (
              <LoadingState title="Загрузка аудита..." />
            ) : auditEvents.length === 0 ? (
              <EmptyState title="Событий пока нет" description="Создание инвайтов, запуск задач и другие действия появятся здесь." />
            ) : (
              <div className="space-y-2.5">
                {auditEvents.map((event) => (
                  <Link
                    key={event.id}
                    to="/audit"
                    className="block rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 transition hover:border-emerald-300 hover:bg-emerald-50"
                  >
                    <p className="text-sm font-semibold text-slate-900">{event.event_type}</p>
                    <p className="mt-1 text-xs text-slate-500">
                      {event.actor} - {formatDate(event.created_at)}
                    </p>
                  </Link>
                ))}
              </div>
            )}
          </div>
        </Card>
      </div>
    </div>
  );
}

function StatCard({ label, value, accent = "text-slate-950" }: { label: string; value: number; accent?: string }) {
  return (
    <Card className="py-4">
      <p className="text-xs font-semibold uppercase tracking-[0.3em] text-slate-500">{label}</p>
      <p className={`mt-3 text-3xl font-extrabold tracking-tight ${accent}`}>{value}</p>
    </Card>
  );
}
