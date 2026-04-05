import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { listAgents } from "../api/agents";
import { TaskCreateForm } from "../components/tasks/TaskCreateForm";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { Notice } from "../components/ui/Notice";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";

export function CommandsPage() {
  const { token } = useHostToken();
  const agentsQuery = useQuery({ queryKey: ["agents", token], queryFn: () => listAgents(token) });
  const [tab, setTab] = useState<"safe" | "dangerous">("safe");

  const agents = agentsQuery.data ?? [];

  if (agentsQuery.isLoading) {
    return <LoadingState title="Загрузка агентов..." />;
  }

  if (agentsQuery.isError) {
    return <ErrorState title="Не удалось загрузить агентов" description="Для создания задачи нужен список агентов." />;
  }

  return (
    <div className="space-y-4">
      <PageHeader
        title="Команды"
        description="Прямой запуск сценариев. Безопасные и опасные действия специально разделены."
      />

      <div className="flex gap-3">
        <Button variant={tab === "safe" ? "primary" : "secondary"} onClick={() => setTab("safe")}>
          Безопасные
        </Button>
        <Button variant={tab === "dangerous" ? "primary" : "secondary"} onClick={() => setTab("dangerous")}>
          Опасные
        </Button>
      </div>

      {tab === "safe" ? (
        <Card>
          <h2 className="text-xl font-bold text-slate-950">Безопасные команды</h2>
          <p className="mt-2 text-sm text-slate-600">
            Только структурированные формы. Для безопасных операций нет поля для сырой shell-команды.
          </p>
          <div className="mt-5">
            <TaskCreateForm agents={agents} mode="safe" />
          </div>
        </Card>
      ) : (
        <Card>
          <h2 className="text-xl font-bold text-slate-950">Опасные команды</h2>
          <div className="mt-4">
            <Notice
              tone="danger"
              title="Осторожно"
              description="Произвольные команды и скрипты вынесены отдельно. Backend сам определяет опасность, проверяет пароль администратора и пишет аудит."
            />
          </div>
          <div className="mt-5">
            <TaskCreateForm agents={agents} mode="dangerous" initialTaskType="custom_command" />
          </div>
        </Card>
      )}
    </div>
  );
}
