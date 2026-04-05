import type { PropsWithChildren } from "react";
import { cn } from "../../lib/format";

export function Card({ children, className }: PropsWithChildren<{ className?: string }>) {
  return (
    <section
      className={cn(
        "rounded-[22px] border border-slate-200 bg-white p-4 shadow-panel",
        className,
      )}
    >
      {children}
    </section>
  );
}
