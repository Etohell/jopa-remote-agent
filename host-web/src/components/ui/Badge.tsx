import { cn } from "../../lib/format";

type Tone = "neutral" | "safe" | "danger" | "success" | "warning";

const toneClasses: Record<Tone, string> = {
  neutral: "bg-slate-100 text-slate-700",
  safe: "bg-emerald-100 text-emerald-800",
  danger: "bg-rose-100 text-rose-800",
  success: "bg-emerald-100 text-emerald-800",
  warning: "bg-slate-200 text-slate-800",
};

export function Badge({ label, tone = "neutral" }: { label: string; tone?: Tone }) {
  return (
    <span className={cn("inline-flex rounded-full px-2.5 py-1 text-xs font-semibold", toneClasses[tone])}>
      {label}
    </span>
  );
}
