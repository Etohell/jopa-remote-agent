import type { PropsWithChildren, ReactNode } from "react";

export function PageHeader({
  title,
  description,
  actions,
}: PropsWithChildren<{ title: string; description: string; actions?: ReactNode }>) {
  return (
    <div className="flex flex-col gap-4 md:flex-row md:items-end md:justify-between">
      <div>
        <p className="text-xs font-semibold uppercase tracking-[0.3em] text-emerald-700">JOPA HOST</p>
        <h1 className="mt-1.5 text-2xl font-extrabold tracking-tight text-slate-950">{title}</h1>
        <p className="mt-1.5 max-w-2xl text-sm leading-6 text-slate-600">{description}</p>
      </div>
      {actions ? <div className="flex flex-wrap gap-3">{actions}</div> : null}
    </div>
  );
}
