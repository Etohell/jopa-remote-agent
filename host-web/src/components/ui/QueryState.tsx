import { Card } from "./Card";

export function LoadingState({ title = "Загрузка данных..." }: { title?: string }) {
  return (
    <Card>
      <div className="flex items-center gap-3 text-sm text-slate-600">
        <div className="h-3 w-3 animate-pulse rounded-full bg-emerald-600" />
        <span>{title}</span>
      </div>
    </Card>
  );
}

export function ErrorState({ title, description }: { title: string; description: string }) {
  return (
    <Card className="border-red-200 bg-red-50">
      <h3 className="text-base font-bold text-red-900">{title}</h3>
      <p className="mt-2 text-sm text-red-800">{description}</p>
    </Card>
  );
}
