import { prettyJson } from "../../lib/format";

export function JsonBlock({ value }: { value: unknown }) {
  return (
    <pre className="max-h-80 overflow-auto rounded-2xl bg-slate-950 p-4 text-xs leading-6 text-emerald-100">
      {prettyJson(value)}
    </pre>
  );
}
