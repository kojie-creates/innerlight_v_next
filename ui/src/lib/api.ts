const USER_ID_KEY = "innerlight_user_id";

function getUserId(): string {
  let id = localStorage.getItem(USER_ID_KEY);
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem(USER_ID_KEY, id);
  }
  return id;
}

const userId = getUserId();

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const res = await fetch(path, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      "X-User-Id": userId,
      ...(init.headers ?? {}),
    },
  });
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`);
  }
  return res.json() as Promise<T>;
}

// ── Agents ──────────────────────────────────────────────────────────────────

export interface Agent {
  id: string;
  name: string;
  signal: string;
  short_description: string;
  revealed_at: string;
  tone: string;
  language: string;
  emphasis: string;
  status: string;
}

export function getAgents(): Promise<{ agents: Agent[] }> {
  return request("/agents");
}

export function updateAgent(
  id: string,
  data: Partial<Pick<Agent, "name" | "short_description">>,
): Promise<Agent> {
  return request(`/agents/${id}`, {
    method: "PATCH",
    body: JSON.stringify(data),
  });
}

export function deleteAgent(id: string): Promise<{ deleted: string }> {
  return request(`/agents/${id}`, { method: "DELETE" });
}

// ── Sessions ─────────────────────────────────────────────────────────────────

export interface Session {
  id: string;
  agent_name: string;
  signal: string;
  message: string;
  response: string;
  timestamp: string;
}

export function getSessions(): Promise<{ sessions: Session[] }> {
  return request("/sessions");
}

// ── State ────────────────────────────────────────────────────────────────────

export interface AppState {
  agents_unlocked: boolean;
  sessions_unlocked: boolean;
}

export function getState(): Promise<AppState> {
  return request("/state");
}

// ── Chat ─────────────────────────────────────────────────────────────────────

export interface ChatResponse {
  response: string;
  agent_name: string | null;
  signal: string | null;
  session_id: string;
}

export function sendChat(message: string): Promise<ChatResponse> {
  return request("/chat", {
    method: "POST",
    body: JSON.stringify({ message }),
  });
}
