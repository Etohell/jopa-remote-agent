import type { PropsWithChildren } from "react";
import { useState } from "react";
import { useHostToken } from "../../hooks/useHostToken";
import { useBackendStatus } from "../../hooks/useBackendStatus";
import { Sidebar } from "./Sidebar";
import { Topbar } from "./Topbar";
import { Button } from "../ui/Button";
import { Field, fieldClassName } from "../ui/Field";
import { Modal } from "../ui/Modal";
import { Notice } from "../ui/Notice";

export function AppShell({ children }: PropsWithChildren) {
  const { token, setToken, clearToken } = useHostToken();
  const backendStatus = useBackendStatus();
  const [isTokenModalOpen, setTokenModalOpen] = useState(false);
  const [draftToken, setDraftToken] = useState(token);

  return (
    <div className="min-h-screen bg-app-glow px-3 py-3 lg:px-4">
      <div className="mx-auto flex max-w-[1500px] flex-col gap-4 lg:flex-row">
        <Sidebar />
        <div className="min-w-0 flex-1 space-y-4">
          <Topbar
            backendStatus={backendStatus.status}
            onChangeToken={() => {
              setDraftToken(token);
              setTokenModalOpen(true);
            }}
          />
          {backendStatus.status === "invalid-token" ? (
            <Notice
              tone="danger"
              title="Сервер отклонил токен хоста"
              description="Сохранённый HOST_API_TOKEN не подходит для этого backend. Обнови его через верхнюю панель."
            />
          ) : null}
          {backendStatus.status === "unreachable" ? (
            <Notice
              tone="warning"
              title="Сервер временно недоступен"
              description="Хост-панель сейчас не может достучаться до backend. Данные на страницах могут быть устаревшими до восстановления связи."
            />
          ) : null}
          <main className="space-y-4">{children}</main>
        </div>
      </div>

      <Modal open={isTokenModalOpen} title="Сменить токен хоста" onClose={() => setTokenModalOpen(false)}>
        <div className="space-y-5">
          <Field label="Токен хоста">
            <input
              type="password"
              className={fieldClassName()}
              value={draftToken}
              onChange={(event) => setDraftToken(event.target.value)}
            />
          </Field>
          <div className="flex flex-wrap justify-end gap-3">
            <Button variant="ghost" onClick={() => setTokenModalOpen(false)}>
              Отмена
            </Button>
            <Button
              variant="danger"
              onClick={() => {
                clearToken();
                setTokenModalOpen(false);
              }}
            >
              Очистить токен
            </Button>
            <Button
              onClick={() => {
                setToken(draftToken.trim());
                setTokenModalOpen(false);
              }}
            >
              Сохранить
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  );
}
