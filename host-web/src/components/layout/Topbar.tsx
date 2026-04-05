import type { BackendStatus } from "../../hooks/useBackendStatus";
import { API_BASE_URL } from "../../lib/constants";
import { Button } from "../ui/Button";
import { Badge } from "../ui/Badge";

const STATUS_META: Record<BackendStatus, { tone: "danger" | "success" | "warning"; label: string }> = {
  checking: { tone: "warning", label: "Проверка" },
  connected: { tone: "success", label: "Подключено" },
  "invalid-token": { tone: "danger", label: "Неверный токен" },
  unreachable: { tone: "danger", label: "Backend недоступен" },
  error: { tone: "danger", label: "Ошибка API" },
};

export function Topbar({ onChangeToken, backendStatus }: { onChangeToken: () => void; backendStatus: BackendStatus }) {
  const meta = STATUS_META[backendStatus];

  return (
    <header className="flex flex-col gap-3 rounded-[22px] border border-slate-200 bg-white px-5 py-3.5 shadow-panel md:flex-row md:items-center md:justify-between">
      <div>
        <p className="text-[11px] font-semibold uppercase tracking-[0.35em] text-slate-500">сервер</p>
        <div className="mt-1.5 flex flex-wrap items-center gap-3">
          <span className="text-sm font-semibold text-slate-900">{API_BASE_URL}</span>
          <Badge label={meta.label} tone={meta.tone} />
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3">
        <div className="rounded-2xl bg-slate-100 px-4 py-2 text-xs font-medium text-slate-600">
          Токен сохранён локально в браузере
        </div>
        <Button variant="secondary" onClick={onChangeToken}>
          Сменить токен
        </Button>
      </div>
    </header>
  );
}
