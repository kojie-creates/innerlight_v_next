import { useState, useRef, useEffect } from "react";
import { sendChat, type ChatResponse } from "@/lib/api";

// WQ-053: UI-side contamination guard — secondary protection against internal
// context block markers appearing on the product surface. The backend is the
// primary fix; this guard catches any future regressions before they render.
const CONTAMINATION_SENTINELS = [
  "[INNERLIGHT IDENTITY CONTEXT]",
  "[INNERLIGHT SIGNAL CONTEXT]",
  "[INNERLIGHT MEMORY CONTEXT]",
  "[INNERLIGHT PERSISTENT CONTEXT]",
];
const CONTAMINATION_FALLBACK = "I'm here. What's on your mind?";

function sanitizeResponse(text: string): string {
  if (CONTAMINATION_SENTINELS.some((s) => text.includes(s))) {
    return CONTAMINATION_FALLBACK;
  }
  return text;
}

interface Message {
  role: "user" | "assistant";
  content: string;
  agentName?: string | null;
}

export default function Chat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const bottomRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  async function send() {
    const text = input.trim();
    if (!text || loading) return;
    setInput("");
    setMessages((prev) => [...prev, { role: "user", content: text }]);
    setLoading(true);
    try {
      const res: ChatResponse = await sendChat(text);
      setMessages((prev) => [
        ...prev,
        {
          role: "assistant",
          content: sanitizeResponse(res.response),
          agentName: res.agent_name,
        },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error — please try again." },
      ]);
    } finally {
      setLoading(false);
    }
  }

  function handleKeyDown(e: React.KeyboardEvent<HTMLTextAreaElement>) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      send();
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Message list */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4">
        {messages.length === 0 && (
          <p className="text-muted-foreground text-sm text-center mt-16">
            Say something to get started.
          </p>
        )}
        {messages.map((msg, i) => (
          <div
            key={i}
            className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
          >
            <div
              className={`max-w-[75%] rounded-lg px-4 py-2.5 text-sm ${
                msg.role === "user"
                  ? "bg-primary text-primary-foreground"
                  : "bg-muted text-foreground"
              }`}
            >
              {msg.role === "assistant" && msg.agentName && (
                <p className="text-xs font-medium mb-1 text-muted-foreground">
                  {msg.agentName}
                </p>
              )}
              <p className="whitespace-pre-wrap">{msg.content}</p>
            </div>
          </div>
        ))}
        {loading && (
          <div className="flex justify-start">
            <div className="bg-muted rounded-lg px-4 py-2.5 text-sm text-muted-foreground">
              Thinking…
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      {/* Input bar */}
      <div className="border-t border-border px-4 py-3 flex gap-2 items-end">
        <textarea
          rows={1}
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Message InnerLight…"
          className="flex-1 resize-none rounded-md border border-input bg-background px-3 py-2 text-sm placeholder:text-muted-foreground focus:outline-none focus:ring-1 focus:ring-ring"
        />
        <button
          onClick={send}
          disabled={loading || !input.trim()}
          className="px-4 py-2 bg-primary text-primary-foreground rounded-md text-sm font-medium disabled:opacity-50 hover:opacity-90 transition-opacity"
        >
          Send
        </button>
      </div>
    </div>
  );
}
