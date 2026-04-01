import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { getState, type AppState } from "@/lib/api";

export default function Home() {
  const [state, setState] = useState<AppState | null>(null);
  const navigate = useNavigate();

  useEffect(() => {
    getState().then(setState).catch(console.error);
  }, []);

  return (
    <div className="flex flex-col items-center justify-center h-full gap-6 p-8">
      <div className="text-center max-w-md">
        <h1 className="text-3xl font-bold tracking-tight mb-2">InnerLight</h1>
        <p className="text-muted-foreground text-sm">
          Your AI-guided personal clarity companion.
        </p>
      </div>

      {state && (
        <div className="flex gap-3 text-sm text-muted-foreground">
          <span className={state.agents_unlocked ? "text-green-600" : ""}>
            {state.agents_unlocked ? "✓ Agents active" : "No agents yet"}
          </span>
          <span>·</span>
          <span className={state.sessions_unlocked ? "text-green-600" : ""}>
            {state.sessions_unlocked ? "✓ Sessions recorded" : "No sessions yet"}
          </span>
        </div>
      )}

      <button
        onClick={() => navigate("/chat")}
        className="px-6 py-2.5 bg-primary text-primary-foreground rounded-md text-sm font-medium hover:opacity-90 transition-opacity"
      >
        Get Started
      </button>
    </div>
  );
}
