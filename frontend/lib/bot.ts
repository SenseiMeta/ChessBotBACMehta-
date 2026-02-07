import { Chess } from "chess.js";

const PIECE_VAL: Record<string, number> = {
  p: 1,
  n: 3,
  b: 3,
  r: 5,
  q: 9,
  k: 0,
};

function materialForWhite(chess: Chess): number {
  let score = 0;
  const board = chess.board();
  for (const row of board) {
    for (const sq of row) {
      if (!sq) continue;
      const v = PIECE_VAL[sq.type] ?? 0;
      score += sq.color === "w" ? v : -v;
    }
  }
  return score;
}

/** Pick a random legal move. */
export function randomMove(chess: Chess): string | null {
  const moves = chess.moves({ verbose: true });
  if (moves.length === 0) return null;
  const m = moves[Math.floor(Math.random() * moves.length)];
  return m.from + m.to + (m.promotion ?? "");
}

/** Prefer captures; else maximize material (white) / minimize (black). */
export function heuristicMove(chess: Chess): string | null {
  const moves = chess.moves({ verbose: true });
  if (moves.length === 0) return null;

  const captures = moves.filter((m) => m.captured);
  if (captures.length > 0) {
    const turn = chess.turn();
    let best = captures[0];
    let bestScore = -Infinity;
    for (const m of captures) {
      const c = new Chess(chess.fen());
      c.move({ from: m.from, to: m.to, promotion: m.promotion });
      const score = materialForWhite(c);
      const improve = turn === "w" ? score > bestScore : score < bestScore;
      if (improve) {
        bestScore = score;
        best = m;
      }
    }
    return best.from + best.to + (best.promotion ?? "");
  }

  const turn = chess.turn();
  let best = moves[0];
  let bestScore = turn === "w" ? -Infinity : Infinity;
  for (const m of moves) {
    const c = new Chess(chess.fen());
    c.move({ from: m.from, to: m.to, promotion: m.promotion });
    const score = materialForWhite(c);
    const improve = turn === "w" ? score > bestScore : score < bestScore;
    if (improve) {
      bestScore = score;
      best = m;
    }
  }
  return best.from + best.to + (best.promotion ?? "");
}
