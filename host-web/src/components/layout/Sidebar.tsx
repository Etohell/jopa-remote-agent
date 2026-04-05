import { NavLink } from "react-router-dom";
import { cn } from "../../lib/format";

const links = [
  { to: "/", label: "Дашборд" },
  { to: "/agents", label: "Агенты" },
  { to: "/tasks", label: "Задачи" },
  { to: "/commands", label: "Команды" },
  { to: "/quick-commands", label: "Быстрые команды" },
  { to: "/invites", label: "Инвайты" },
  { to: "/audit", label: "Аудит" },
];

export function Sidebar() {
  return (
    <aside className="w-full rounded-[24px] border border-slate-800 bg-slate-900 p-4 text-white shadow-panel lg:sticky lg:top-4 lg:w-60 lg:self-start">
      <div className="rounded-[18px] bg-slate-800 p-3.5">
        <p className="text-[11px] font-semibold uppercase tracking-[0.35em] text-emerald-300">JOPA</p>
        <h1 className="mt-1.5 text-2xl font-extrabold tracking-tight">Хост</h1>
        <p className="mt-1.5 text-sm text-slate-300">
          Компактная панель управления агентами, задачами и подключением.
        </p>
      </div>

      <nav className="mt-4 rounded-[18px] bg-slate-800/70 p-2 space-y-1.5">
        {links.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.to === "/"}
            className={({ isActive }) =>
              cn(
                "block rounded-2xl px-3.5 py-2.5 text-sm font-semibold transition",
                isActive ? "bg-emerald-500 text-slate-950 shadow-sm" : "text-slate-300 hover:bg-slate-700 hover:text-white",
              )
            }
          >
            {link.label}
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
