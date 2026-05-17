export function LoadingIndicator() {
  return (
    <div className="flex items-center gap-2 rounded-2xl bg-white/80 px-4 py-3 text-sm text-slate-500 shadow-sm">
      <span className="h-2 w-2 animate-bounce rounded-full bg-teal [animation-delay:-0.2s]" />
      <span className="h-2 w-2 animate-bounce rounded-full bg-coral [animation-delay:-0.1s]" />
      <span className="h-2 w-2 animate-bounce rounded-full bg-sand" />
      <span className="ml-2">Searching documents and drafting a grounded answer...</span>
    </div>
  );
}
