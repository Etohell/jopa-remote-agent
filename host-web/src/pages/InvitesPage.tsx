import { useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createInvite, listInvites } from "../api/invites";
import { Button } from "../components/ui/Button";
import { Card } from "../components/ui/Card";
import { EmptyState } from "../components/ui/EmptyState";
import { Field, fieldClassName } from "../components/ui/Field";
import { Notice } from "../components/ui/Notice";
import { PageHeader } from "../components/ui/PageHeader";
import { ErrorState, LoadingState } from "../components/ui/QueryState";
import { useHostToken } from "../hooks/useHostToken";
import { extractErrorMessage, formatDate } from "../lib/format";

export function InvitesPage() {
  const { token } = useHostToken();
  const queryClient = useQueryClient();
  const [expiresInHours, setExpiresInHours] = useState("24");
  const invitesQuery = useQuery({ queryKey: ["invites", token], queryFn: () => listInvites(token) });

  const mutation = useMutation({
    mutationFn: () => createInvite(token, { expires_in_hours: Number(expiresInHours || 24) }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ["invites"] });
    },
  });

  const invites = invitesQuery.data ?? [];

  return (
    <div className="space-y-4">
      <PageHeader
        title="Инвайты"
        description="Одноразовые коды для подключения новых машин к backend."
        actions={
          <Button onClick={() => mutation.mutate()} disabled={mutation.isPending}>
            {mutation.isPending ? "Создание..." : "Создать код"}
          </Button>
        }
      />

      <Card>
        <div className="grid gap-4 md:max-w-sm">
          <Field label="Срок действия (часы)">
            <input
              className={fieldClassName()}
              value={expiresInHours}
              onChange={(event) => setExpiresInHours(event.target.value)}
              placeholder="24"
            />
          </Field>
        </div>
        {mutation.isError ? (
          <div className="mt-4">
            <Notice tone="danger" title="Не удалось создать инвайт" description={mutation.error instanceof Error ? mutation.error.message : "Ошибка запроса"} />
          </div>
        ) : null}
      </Card>

      {invitesQuery.isLoading ? (
        <LoadingState title="Загрузка инвайтов..." />
      ) : invitesQuery.isError ? (
        <ErrorState title="Не удалось загрузить инвайты" description={extractErrorMessage(invitesQuery.error)} />
      ) : (
        <Card className="overflow-hidden p-0">
          {invites.length === 0 ? (
            <div className="p-6">
              <EmptyState title="Инвайтов пока нет" description="Создай код приглашения, и он появится здесь." />
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full text-left text-sm">
                <thead className="bg-slate-50 text-xs uppercase tracking-[0.2em] text-slate-500">
                  <tr>
                    <th className="px-5 py-4">Код</th>
                    <th className="px-5 py-4">Создан</th>
                    <th className="px-5 py-4">Истекает</th>
                    <th className="px-5 py-4">Использован</th>
                  </tr>
                </thead>
                <tbody>
                  {invites.map((invite) => (
                    <tr key={`${invite.id}-${invite.code}`} className="border-t border-slate-100">
                      <td className="px-5 py-4 font-mono text-sm font-semibold text-slate-900">{invite.code}</td>
                      <td className="px-5 py-4 text-slate-600">{formatDate(invite.created_at)}</td>
                      <td className="px-5 py-4 text-slate-600">{formatDate(invite.expires_at)}</td>
                      <td className="px-5 py-4 text-slate-600">{formatDate(invite.used_at)}</td>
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
