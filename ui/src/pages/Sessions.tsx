import { useEffect, useState } from "react";
import { getSessions, type Session } from "@/lib/api";

export default function Sessions() {
  const [sessions, setSessions] = useState<Session[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getSessions()
      .then((r) => setSessions(r.sessions))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="p-8 text-sm text-muted-foreground">Loading sessions…</div>
    );
  }

  return (
    <div className="p-8">
      <h2 className="text-xl font-semibold mb-6">Sessions</h2>
      {sessions.length === 0 ? (
        <p className="text-muted-foreground text-sm">
          No sessions recorded yet.
        </p>
      ) : (
        <div className="space-y-4 max-w-2xl">
          {sessions.map((s) => (
            <div
              key={s.id}
              className="border border-border rounded-lg p-4 space-y-2"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-muted-foreground uppercase tracking-wide">
                  {s.agent_name ?? "—"} · {s.signal ?? "—"}
                </span>
                <span className="text-xs text-muted-foreground">
                  {new Date(s.timestamp).toLocaleString()}
                </span>
              </div>
              <p className="text-sm font-medium">{s.message}</p>
              <p className="text-sm text-muted-foreground whitespace-pre-wrap">
                {s.response}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
