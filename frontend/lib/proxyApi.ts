/**
 * Calls Next.js API routes (same origin) which proxy to BACKEND_URL.
 * Set NEXT_PUBLIC_BACKEND_URL (e.g. http://127.0.0.1:8000) for Backend mode.
 */

async function apiFetch(path: string, init?: RequestInit): Promise<Response> {
  return fetch(path, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
}

export type NewGameBody = { mode: string; you: "white" | "black"; fen?: string };
export type NewGameResponse = { game_id: string; fen: string; status: string };

export async function createGame(body: NewGameBody): Promise<NewGameResponse> {
  const res = await apiFetch("/api/new_game", {
    method: "POST",
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export type MoveBody = { game_id: string; move: string };
export type MoveResponse = { fen: string; status: string; bot_move_san?: string; result?: string };

export async function sendMove(body: MoveBody): Promise<MoveResponse> {
  const res = await apiFetch("/api/move", {
    method: "POST",
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}

export type StateResponse = { fen: string; moves?: { uci: string; san: string }[] };

export async function getState(gameId: string): Promise<StateResponse> {
  const res = await apiFetch(`/api/state/${gameId}`);
  if (!res.ok) throw new Error(await res.text());
  return res.json();
}
