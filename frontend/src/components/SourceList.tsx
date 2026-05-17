import type { Source } from "../types/chat";

interface SourceListProps {
  sources: Source[];
}

export function SourceList({ sources }: SourceListProps) {
  if (!sources.length) {
    return null;
  }

  return (
    <div className="mt-3 space-y-2 rounded-2xl border border-slate-200 bg-slate-50/80 p-3">
      <p className="text-xs font-semibold uppercase tracking-[0.2em] text-slate-500">Sources</p>
      {sources.map((source, index) => (
        <div key={`${source.document}-${index}`} className="rounded-xl bg-white p-3 shadow-sm">
          <div className="flex flex-wrap items-center gap-2 text-xs text-slate-500">
            <span className="font-semibold text-ink">{source.property_name}</span>
            <span>{source.document}</span>
            <span>Section: {source.section}</span>
          </div>
          <p className="mt-2 text-sm leading-6 text-slate-600">{source.snippet}</p>
        </div>
      ))}
    </div>
  );
}
