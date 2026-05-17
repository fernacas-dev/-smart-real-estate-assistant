import type { ChatMessage } from "../types/chat";
import { SourceList } from "./SourceList";

interface MessageBubbleProps {
  message: ChatMessage;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === "user";

  return (
    <div className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div className={`max-w-3xl rounded-[28px] px-5 py-4 shadow-sm ${isUser ? "bg-ink text-white" : "bg-white/95 text-ink"}`}>
        <p className="m-0 whitespace-pre-wrap text-[15px] leading-7">{message.text}</p>
        {!isUser && message.confidence && (
          <div className="mt-3 flex flex-wrap items-center gap-2 text-xs text-slate-500">
            <span className="rounded-full bg-slate-100 px-2 py-1 font-medium">Confidence: {message.confidence}</span>
            {message.matched_properties?.length ? (
              <span className="rounded-full bg-slate-100 px-2 py-1 font-medium">
                Matched: {message.matched_properties.join(", ")}
              </span>
            ) : null}
          </div>
        )}
        {!isUser && message.sources ? <SourceList sources={message.sources} /> : null}
      </div>
    </div>
  );
}
