import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { listAgents } from "../api/agents";
import { ApiError } from "../api/client";
import { getTask, getTaskResult } from "../api/tasks";
import { Badge } from "../components/ui/Badge";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { JsonBlock } from "../components/ui/JsonBlock";
import { Notice } from "../components/ui/Notice";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatDate, formatRisk, formatTaskStatus, formatTaskType } from "../lib/format";

export function TaskDetailsPage() {
  const { taskId = "" } = useParams();
  const { token } = useHostToken();
  const taskQuery = useQuery({
    queryKey: ["task", token, taskId],
    queryFn: () => getTask(token, taskId),
    retry: false,
    refetchInterval: (query) => {
      const task = query.state.data;
      return task && (task.status === "pending" || task.status === "running") ? 3_000 : false;
    },
  });
  const agentsQuery = useQuery({
    queryKey: ["agents", token],
    queryFn: () => listAgents(token),
    refetchInterval: 5_000,
    retry: false,
  });
  const taskResultQuery = useQuery({
    queryKey: ["task-result", token, taskId],
    queryFn: () => getTaskResult(token, taskId),
    retry: false,
    refetchInterval: (query) => {
      const task = taskQuery.data;
      if (!task) return false;
      const isTaskActive = task.status === "pending" || task.status === "running";
      return isTaskActive ? 3_000 : false;
    },
  });

  const task = taskQuery.data;
  const agents = agentsQuery.data ?? [];
  const agent = agents.find((entry) => entry.id === task?.agent_id);
  const hasNoResultYet = taskResultQuery.error instanceof ApiError && taskResultQuery.error.status === 404;
  const isTaskActive = task?.status === "pending" || task?.status === "running";

  if (taskQuery.isLoading) {
    return <LoadingState title="Загрузка задачи..." />;
  }

  if (taskQuery.isError) {
    return <ErrorState title="Не удалось загрузить задачу" description={extractErrorMessage(taskQuery.error)} />;
  }

  if (!task) {
    return <EmptyState title="Задача не найдена" description="Backend не смог найти эту задачу." />;
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title={`Задача ${task.id.slice(0, 8)}`}
        description="Метаданные выполнения и результат, который backend получил от агента."
        actions={
          <Link className="text-sm font-semibold text-emerald-700" to="/tasks">
            Назад
          </Link>
        }
      />

      {isTaskActive ? (
        <Notice title="Задача ещё выполняется" description="Страница автоматически обновляется, пока задача ожидает или выполняется." />
      ) : null}

      <div className="grid gap-4 xl:grid-cols-[0.9fr_1.1fr]">
        <Card>
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-bold text-slate-950">Метаданные</h2>
            <Badge label={formatRisk(task.is_dangerous)} tone={task.is_dangerous ? "danger" : "safe"} />
          </div>
          <dl className="mt-4 grid gap-4 text-sm">
            <Item label="ID задачи" value={task.id} />
            <Item label="Агент" value={agent ? `${agent.name} (${agent.hostname})` : task.agent_id} />
            <Item label="Тип задачи" value={formatTaskType(task.task_type)} />
            <Item label="Статус" value={formatTaskStatus(task.status)} />
            <Item label="Создана" value={formatDate(task.created_at)} />
            <Item label="Старт" value={formatDate(task.started_at)} />
            <Item label="Финиш" value={formatDate(task.finished_at)} />
          </dl>
        </Card>

        <Card>
          <h2 className="text-lg font-bold text-slate-950">params_json</h2>
          <div className="mt-4">
            <JsonBlock value={task.params_json} />
          </div>
        </Card>
      </div>

      {taskResultQuery.isLoading ? (
        <LoadingState title="Загрузка результата..." />
      ) : taskResultQuery.isError && !hasNoResultYet ? (
        <ErrorState title="Не удалось загрузить результат" description={extractErrorMessage(taskResultQuery.error)} />
      ) : hasNoResultYet ? (
        <Notice
          tone="warning"
          title="Результат пока недоступен"
          description="У этой задачи ещё нет TaskResult. Либо она ещё выполняется, либо агент не успел отправить ответ."
        />
      ) : taskResultQuery.data ? (
        <div className="grid gap-4 xl:grid-cols-[0.85fr_1.15fr]">
          <Card>
            <div className="flex items-center justify-between">
              <h2 className="text-lg font-bold text-slate-950">Итог</h2>
              <Badge label={taskResultQuery.data.success ? "Успешно" : "Ошибка"} tone={taskResultQuery.data.success ? "safe" : "danger"} />
            </div>
            <dl className="mt-4 grid gap-4 text-sm">
              <Item label="ID результата" value={taskResultQuery.data.id} />
              <Item label="Код выхода" value={String(taskResultQuery.data.exit_code)} />
              <Item label="Успех" value={taskResultQuery.data.success ? "да" : "нет"} />
              <Item label="Создан" value={formatDate(taskResultQuery.data.created_at)} />
            </dl>
          </Card>

          <Card>
            <h2 className="text-lg font-bold text-slate-950">stdout</h2>
            <div className="mt-4">
              <TextBlock value={taskResultQuery.data.stdout} />
            </div>
            <h2 className="mt-6 text-lg font-bold text-slate-950">stderr</h2>
            <div className="mt-4">
              <TextBlock value={taskResultQuery.data.stderr} />
            </div>
          </Card>
        </div>
      ) : null}
    </div>
  );
}

function Item({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-2xl bg-slate-50 p-4">
      <dt className="text-xs uppercase tracking-[0.2em] text-slate-500">{label}</dt>
      <dd className="mt-2 break-all font-semibold text-slate-900">{value}</dd>
    </div>
  );
}

function TextBlock({ value }: { value: string }) {
  return <pre className="max-h-80 overflow-auto rounded-2xl bg-slate-900 p-4 text-xs leading-6 text-emerald-100">{value || "(пусто)"}</pre>;
}
