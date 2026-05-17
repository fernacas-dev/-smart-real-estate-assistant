import { useState } from "react";

import { sendChatMessage } from "../services/api";
import type { ChatMessage } from "../types/chat";
import { LoadingIndicator } from "./LoadingIndicator";
import { MessageBubble } from "./MessageBubble";

const starterMessage: ChatMessage = {
  id: "starter",
  role: "assistant",
  text: "Ask about price, amenities, pet policies, bedroom count, or compare properties. I'll answer only from the indexed documents.",
};

export function ChatWindow() {
  const [messages, setMessages] = useState<ChatMessage[]>([starterMessage]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState<string>();

  async function handleSend() {
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      text: trimmed,
    };

    setMessages((current) => [...current, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await sendChatMessage(trimmed, sessionId);
      setSessionId(response.session_id);
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: response.answer,
          sources: response.sources,
          confidence: response.confidence,
          matched_properties: response.matched_properties,
        },
      ]);
    } catch (error) {
      setMessages((current) => [
        ...current,
        {
          id: crypto.randomUUID(),
          role: "assistant",
          text: "The assistant could not complete that request right now. Check the backend connection and try again.",
          confidence: "low",
          sources: [],
        },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="flex h-full flex-col rounded-[32px] border border-white/60 bg-white/55 p-5 shadow-panel backdrop-blur">
      <div className="mb-4">
        <p className="mb-2 text-xs font-semibold uppercase tracking-[0.25em] text-teal">Grounded conversation</p>
        <h2 className="m-0 text-2xl font-bold text-ink">Ask about the Curitiba portfolio</h2>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto pr-1">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        {loading ? <LoadingIndicator /> : null}
      </div>

      <div className="mt-5 rounded-[28px] border border-slate-200 bg-white p-3 shadow-sm">
        <textarea
          className="min-h-28 w-full resize-none border-0 bg-transparent text-[15px] leading-7 text-ink outline-none placeholder:text-slate-400"
          placeholder="Which properties allow pets and have more than two bedrooms?"
          value={input}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              void handleSend();
            }
          }}
        />
        <div className="mt-3 flex items-center justify-between">
          <p className="m-0 text-xs text-slate-500">Enter sends. Shift + Enter adds a line break.</p>
          <button
            type="button"
            onClick={() => void handleSend()}
            className="rounded-full bg-ink px-5 py-3 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:cursor-not-allowed disabled:opacity-50"
            disabled={loading || !input.trim()}
          >
            Send message
          </button>
        </div>
      </div>
    </section>
  );
}
