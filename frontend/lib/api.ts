const BACKEND_URL = process.env.NEXT_PUBLIC_BACKEND_URL ?? "http://127.0.0.1:8000";

export type NewGameBody = {
  mode: "random" | "heuristic" | "ml";
  you: "white" | "black";
  fen?: string;
};

export type NewGameResponse = {
  game_id: string;
  fen: string;
  moves: { uci: string; san: string }[];
  status: string;
};

export type MoveBody = {
  game_id: string;
  move: string;
};

export type MoveResponse = {
  fen: string;
  bot_move_san?: string | null;
  bot_move_uci?: string | null;
  status: string;
  result?: string;
};

export type StateResponse = {
  fen: string;
  status?: string;
  moves: { uci: string; san: string }[];
};

export async function createGame(body: NewGameBody): Promise<NewGameResponse> {
  const res = await fetch(`${BACKEND_URL}/new_game`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const text = await res.text();
    throw new Error(text || `HTTP ${res.status}`);
  }
  return res.json();
}

export async function sendMove(body: MoveBody): Promise<MoveResponse> {
  const res = await fetch(`${BACKEND_URL}/move`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    throw new Error((data as { detail?: string }).detail ?? `HTTP ${res.status}`);
  }
  return res.json();
}

export async function getState(gameId: string): Promise<StateResponse> {
  const res = await fetch(`${BACKEND_URL}/state/${gameId}`);
  if (!res.ok) throw new Error(`HTTP ${res.status}`);
  return res.json();
}
