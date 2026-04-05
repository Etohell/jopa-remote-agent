import { FormEvent, useState } from "react";
import { API_BASE_URL } from "../../lib/constants";
import { useHostToken } from "../../hooks/useHostToken";
import { Button } from "../ui/Button";
import { Card } from "../ui/Card";
import { Field, fieldClassName } from "../ui/Field";

export function TokenGate() {
  const { setToken } = useHostToken();
  const [value, setValue] = useState("");

  function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!value.trim()) return;
    setToken(value.trim());
  }

  return (
    <main className="min-h-screen bg-app-glow px-4 py-8">
      <div className="mx-auto max-w-4xl">
        <Card className="overflow-hidden p-0">
          <div className="grid gap-0 lg:grid-cols-[1.1fr_0.9fr]">
            <div className="bg-slate-900 p-8 text-white lg:p-10">
              <p className="text-xs font-semibold uppercase tracking-[0.35em] text-emerald-300">JOPA</p>
              <h1 className="mt-4 text-4xl font-extrabold tracking-tight">
                Хост-панель управления
              </h1>
              <p className="mt-4 max-w-lg text-sm leading-7 text-slate-300">
                Минималистичная консоль для работы с агентами, задачами и быстрыми командами.
              </p>
              <div className="mt-8 rounded-[24px] bg-white/10 p-5">
                <p className="text-xs uppercase tracking-[0.3em] text-slate-300">Адрес backend</p>
                <p className="mt-2 text-lg font-semibold">{API_BASE_URL}</p>
              </div>
            </div>

            <div className="p-8 lg:p-10">
              <h2 className="text-2xl font-bold text-slate-950">Подключение</h2>
              <p className="mt-2 text-sm text-slate-600">
                Вставь `HOST_API_TOKEN`, который используется на backend. Позже его можно сменить через верхнюю панель.
              </p>

              <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
                <Field label="Токен хоста">
                  <input
                    type="password"
                    value={value}
                    onChange={(event) => setValue(event.target.value)}
                    className={fieldClassName()}
                    placeholder="Введи host token"
                  />
                </Field>
                <Button className="w-full" type="submit">
                  Открыть панель
                </Button>
              </form>
            </div>
          </div>
        </Card>
      </div>
    </main>
  );
}
