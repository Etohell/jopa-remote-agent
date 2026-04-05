import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { listAgents } from "../api/agents";
import { listAuditEvents } from "../api/audit";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { Field, fieldClassName } from "../components/ui/Field";
import { JsonBlock } from "../components/ui/JsonBlock";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatDate } from "../lib/format";

export function AuditPage() {
  const { token } = useHostToken();
  const [eventType, setEventType] = useState("");
  const [agentId, setAgentId] = useState("");
  const agentsQuery = useQuery({ queryKey: ["agents", token], queryFn: () => listAgents(token) });
  const auditQuery = useQuery({
    queryKey: ["audit", token, eventType, agentId],
    queryFn: () =>
      listAuditEvents(token, {
        limit: 100,
        event_type: eventType || undefined,
        agent_id: agentId || undefined,
      }),
  });

  const agents = agentsQuery.data ?? [];
  const auditEvents = useMemo(() => auditQuery.data ?? [], [auditQuery.data]);

  return (
    <div className="space-y-4">
      <PageHeader title="Аудит" description="События безопасности и системные действия, записанные backend." />

      <Card>
        <div className="grid gap-4 md:grid-cols-2">
          <Field label="Тип события">
            <input
              className={fieldClassName()}
              value={eventType}
              onChange={(event) => setEventType(event.target.value)}
              placeholder="task_created"
            />
          </Field>
          <Field label="Агент">
            <select className={fieldClassName()} value={agentId} onChange={(event) => setAgentId(event.target.value)}>
              <option value="">Все агенты</option>
              {agents.map((agent) => (
                <option key={agent.id} value={agent.id}>
                  {agent.name} ({agent.hostname})
                </option>
              ))}
            </select>
          </Field>
        </div>
      </Card>

      {auditQuery.isLoading ? (
        <LoadingState title="Загрузка аудита..." />
      ) : auditQuery.isError ? (
        <ErrorState title="Не удалось загрузить аудит" description={extractErrorMessage(auditQuery.error)} />
      ) : (
        <Card className="overflow-hidden p-0">
          {auditEvents.length === 0 ? (
            <div className="p-6">
              <EmptyState title="События не найдены" description="Попробуй расширить фильтр или создай новую активность из host UI." />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase tracking-[0.2em] text-slate-500">
                  <tr>
                    <th className="px-5 py-4">Создано</th>
                    <th className="px-5 py-4">Тип события</th>
                    <th className="px-5 py-4">Актор</th>
                    <th className="px-5 py-4">Агент</th>
                    <th className="px-5 py-4">details_json</th>
                  </tr>
                </thead>
                <tbody>
                  {auditEvents.map((event) => (
                    <tr key={event.id} className="border-t border-slate-100 align-top">
                      <td className="px-5 py-4 text-slate-600">{formatDate(event.created_at)}</td>
                      <td className="px-5 py-4 font-semibold text-slate-900">{event.event_type}</td>
                      <td className="px-5 py-4 text-slate-600">{event.actor}</td>
                      <td className="px-5 py-4 text-slate-600">
                        {agents.find((agent) => agent.id === event.agent_id)?.name ?? event.agent_id ?? "-"}
                      </td>
                      <td className="px-5 py-4">
                        <JsonBlock value={event.details_json} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </Card>
      )}
    </div>
  );
}
