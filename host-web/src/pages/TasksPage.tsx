import { ReactNode, useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Link } from "react-router-dom";
import { listAgents } from "../api/agents";
import { listTasks } from "../api/tasks";
import { Badge } from "../components/ui/Badge";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatDate, formatRisk, formatTaskStatus, formatTaskType, shortId } from "../lib/format";

export function TasksPage() {
  const { token } = useHostToken();
  const tasksQuery = useQuery({
    queryKey: ["tasks", token],
    queryFn: () => listTasks(token),
    refetchInterval: 5_000,
  });
  const agentsQuery = useQuery({
    queryKey: ["agents", token],
    queryFn: () => listAgents(token),
    refetchInterval: 5_000,
    retry: false,
  });
  const [selectedAgentId, setSelectedAgentId] = useState("all");
  const [selectedStatus, setSelectedStatus] = useState("all");
  const [selectedTaskType, setSelectedTaskType] = useState("all");

  const tasks = tasksQuery.data ?? [];
  const agents = agentsQuery.data ?? [];
  const agentMap = new Map(agents.map((agent) => [agent.id, agent]));
  const taskTypes = Array.from(new Set(tasks.map((task) => task.task_type)));

  const filteredTasks = useMemo(
    () =>
      tasks.filter((task) => {
        if (selectedAgentId !== "all" && task.agent_id !== selectedAgentId) return false;
        if (selectedStatus !== "all" && task.status !== selectedStatus) return false;
        if (selectedTaskType !== "all" && task.task_type !== selectedTaskType) return false;
        return true;
      }),
    [selectedAgentId, selectedStatus, selectedTaskType, tasks],
  );

  if (tasksQuery.isLoading) {
    return <LoadingState title="Загрузка задач..." />;
  }

  if (tasksQuery.isError) {
    return <ErrorState title="Не удалось загрузить задачи" description={extractErrorMessage(tasksQuery.error)} />;
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Задачи"
        description="История выполнения всех операций. Задача — это экземпляр выполнения, а не шаблон."
      />

      <Card>
        <div className="grid gap-4 md:grid-cols-3">
          <Filter label="Агент" value={selectedAgentId} onChange={setSelectedAgentId}>
            <option value="all">Все агенты</option>
            {agents.map((agent) => (
              <option key={agent.id} value={agent.id}>
                {agent.name}
              </option>
            ))}
          </Filter>
          <Filter label="Статус" value={selectedStatus} onChange={setSelectedStatus}>
            <option value="all">Все статусы</option>
            <option value="pending">Ожидает</option>
            <option value="running">Выполняется</option>
            <option value="success">Успешно</option>
            <option value="failed">Ошибка</option>
          </Filter>
          <Filter label="Тип задачи" value={selectedTaskType} onChange={setSelectedTaskType}>
            <option value="all">Все типы</option>
            {taskTypes.map((taskType) => (
              <option key={taskType} value={taskType}>
                {formatTaskType(taskType)}
              </option>
            ))}
          </Filter>
        </div>
      </Card>

      <Card className="overflow-hidden p-0">
        {filteredTasks.length === 0 ? (
          <div className="p-6">
            <EmptyState title="Подходящих задач нет" description="Измени фильтры или создай новую задачу из разделов агентов, команд или быстрых команд." />
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="min-w-full text-left text-sm">
              <thead className="bg-slate-50 text-xs uppercase tracking-[0.2em] text-slate-500">
                <tr>
                  <th className="px-5 py-4">ID</th>
                  <th className="px-5 py-4">Агент</th>
                  <th className="px-5 py-4">Тип</th>
                  <th className="px-5 py-4">Риск</th>
                  <th className="px-5 py-4">Статус</th>
                  <th className="px-5 py-4">Создана</th>
                  <th className="px-5 py-4">Старт</th>
                  <th className="px-5 py-4">Финиш</th>
                  <th className="px-5 py-4">Действия</th>
                </tr>
              </thead>
              <tbody>
                {filteredTasks.map((task) => (
                  <tr key={task.id} className="border-t border-slate-100">
                    <td className="px-5 py-4 font-mono text-xs text-slate-700">{shortId(task.id)}</td>
                    <td className="px-5 py-4 text-slate-600">{agentMap.get(task.agent_id)?.name ?? task.agent_id}</td>
                    <td className="px-5 py-4 font-semibold text-slate-900">{formatTaskType(task.task_type)}</td>
                    <td className="px-5 py-4">
                      <Badge label={formatRisk(task.is_dangerous)} tone={task.is_dangerous ? "danger" : "safe"} />
                    </td>
                    <td className="px-5 py-4">
                      <Badge
                        label={formatTaskStatus(task.status)}
                        tone={task.status === "failed" ? "danger" : task.status === "running" ? "warning" : task.status === "success" ? "success" : "neutral"}
                      />
                    </td>
                    <td className="px-5 py-4 text-slate-600">{formatDate(task.created_at)}</td>
                    <td className="px-5 py-4 text-slate-600">{formatDate(task.started_at)}</td>
                    <td className="px-5 py-4 text-slate-600">{formatDate(task.finished_at)}</td>
                    <td className="px-5 py-4">
                      <Link className="font-semibold text-emerald-700" to={`/tasks/${task.id}`}>
                        Подробнее
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
    </div>
  );
}

function Filter({
  label,
  value,
  onChange,
  children,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  children: ReactNode;
}) {
  return (
    <label className="block space-y-2">
      <span className="text-xs uppercase tracking-[0.2em] text-slate-500">{label}</span>
      <select
        className="w-full rounded-2xl border border-slate-200 bg-white px-3.5 py-2.5 text-sm text-slate-900"
        value={value}
        onChange={(event) => onChange(event.target.value)}
      >
        {children}
      </select>
    </label>
  );
}
