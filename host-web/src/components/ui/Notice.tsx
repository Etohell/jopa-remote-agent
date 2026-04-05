import { cn } from "../../lib/format";

type Tone = "info" | "warning" | "danger";

const toneClassMap: Record<Tone, string> = {
  info: "border-emerald-200 bg-emerald-50 text-emerald-900",
  warning: "border-slate-300 bg-slate-100 text-slate-800",
  danger: "border-rose-200 bg-rose-50 text-rose-900",
};

export function Notice({
  title,
  description,
  tone = "info",
}: {
  title: string;
  description: string;
  tone?: Tone;
}) {
  return (
    <div className={cn("rounded-2xl border p-3.5 text-sm", toneClassMap[tone])}>
      <p className="font-semibold">{title}</p>
      <p className="mt-1 opacity-90">{description}</p>
    </div>
  );
}
