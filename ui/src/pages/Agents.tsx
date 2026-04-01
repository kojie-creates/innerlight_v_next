import { useEffect, useState } from "react";
import { getAgents, updateAgent, deleteAgent, type Agent } from "@/lib/api";

export default function Agents() {
  const [agents, setAgents] = useState<Agent[]>([]);
  const [editing, setEditing] = useState<Record<string, Partial<Agent>>>({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    getAgents()
      .then((r) => setAgents(r.agents))
      .catch(console.error)
      .finally(() => setLoading(false));
  }, []);

  function onChange(id: string, field: "name" | "persona", value: string) {
    setEditing((prev) => ({
      ...prev,
      [id]: { ...prev[id], [field]: value },
    }));
  }

  async function save(id: string) {
    const patch = editing[id];
    if (!patch) return;
    try {
      const updated = await updateAgent(id, patch);
      setAgents((prev) => prev.map((a) => (a.id === id ? updated : a)));
      setEditing((prev) => {
        const next = { ...prev };
        delete next[id];
        return next;
      });
    } catch (err) {
      console.error(err);
    }
  }

  async function remove(id: string) {
    try {
      await deleteAgent(id);
      setAgents((prev) => prev.filter((a) => a.id !== id));
    } catch (err) {
      console.error(err);
    }
  }

  if (loading) {
    return (
      <div className="p-8 text-sm text-muted-foreground">Loading agents…</div>
    );
  }

  return (
    <div className="p-8">
      <h2 className="text-xl font-semibold mb-6">Agents</h2>
      {agents.length === 0 ? (
        <p className="text-muted-foreground text-sm">
          No agents yet. Start chatting to reveal them.
        </p>
      ) : (
        <div className="grid gap-4 max-w-2xl">
          {agents.map((agent) => {
            const draft = editing[agent.id] ?? {};
            return (
              <div
                key={agent.id}
                className="border border-border rounded-lg p-4 space-y-3"
                data-id={agent.id}
              >
                <div className="flex items-center justify-between">
                  <span className="text-xs text-muted-foreground uppercase tracking-wide">
                    {agent.signal}
                  </span>
                  <button
                    onClick={() => remove(agent.id)}
                    className="text-xs text-destructive hover:underline"
                  >
                    Delete
                  </button>
                </div>
                <input
                  className="w-full rounded-md border border-input bg-background px-3 py-1.5 text-sm focus:outline-none focus:ring-1 focus:ring-ring"
                  value={draft.name ?? agent.name}
                  onChange={(e) => onChange(agent.id, "name", e.target.value)}
                />
                <textarea
                  rows={3}
                  className="w-full resize-none rounded-md border border-input bg-background px-3 py-1.5 text-sm focus:outline-none focus:ring-1 focus:ring-ring"
                  value={draft.persona ?? agent.persona}
                  onChange={(e) =>
                    onChange(agent.id, "persona", e.target.value)
                  }
                />
                {editing[agent.id] && (
                  <button
                    onClick={() => save(agent.id)}
                    className="px-4 py-1.5 bg-primary text-primary-foreground rounded-md text-xs font-medium hover:opacity-90 transition-opacity"
                  >
                    Save
                  </button>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
