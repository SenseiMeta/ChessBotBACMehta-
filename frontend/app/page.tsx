"use client";

/**
 * Chess Bot – ML mode uses backend API for policy bot; random/heuristic run locally.
 */

import { useCallback, useEffect, useState } from "react";
import { Chess } from "chess.js";
import { ChessBoard } from "@/components/ChessBoard";
import { Controls } from "@/components/Controls";
import { MoveList } from "@/components/MoveList";
import { StatusBar } from "@/components/StatusBar";
import { PromotionModal } from "@/components/PromotionModal";
import { useToast } from "@/components/Toaster";
import { randomMove, heuristicMove } from "@/lib/bot";
import { createGame, sendMove } from "@/lib/api";

type Mode = "random" | "heuristic" | "ml";
type You = "white" | "black";

const START_FEN = "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1";
const BOT_DELAY_MS = 300;

function getStatusAndResult(fen: string): { status: string; result?: string } {
  const chess = new Chess(fen);
  if (chess.isCheckmate())
    return { status: "checkmate", result: chess.turn() === "w" ? "0-1" : "1-0" };
  if (chess.isStalemate()) return { status: "stalemate", result: "1/2-1/2" };
  if (chess.isDraw()) return { status: "draw", result: "1/2-1/2" };
  if (chess.inCheck()) return { status: "check" };
  return { status: "ongoing" };
}

export default function Home() {
  const toast = useToast();
  const [fen, setFen] = useState(START_FEN);
  const [moves, setMoves] = useState<{ uci: string; san: string }[]>([]);
  const [lastMove, setLastMove] = useState<{ from: string; to: string } | null>(null);
  const [status, setStatus] = useState("ongoing");
  const [result, setResult] = useState<string | undefined>();
  const [mode, setMode] = useState<Mode>("ml");
  const [you, setYou] = useState<You>("white");
  const [gameId, setGameId] = useState<string | null>(null);
  const [botThinking, setBotThinking] = useState(false);
  const [mlApiFailed, setMlApiFailed] = useState(false);
  const [fenOverride, setFenOverride] = useState("");
  const [boardOrientation, setBoardOrientation] = useState<"white" | "black">("white");
  const [undoFen, setUndoFen] = useState<string | null>(null);
  const [undoMoves, setUndoMoves] = useState<{ uci: string; san: string }[]>([]);
  const [promotionPending, setPromotionPending] = useState<{ from: string; to: string } | null>(null);

  const { status: derivedStatus, result: derivedResult } = getStatusAndResult(fen);
  const turn = new Chess(fen).turn() === "w" ? "white" : "black";

  const applyLocalMove = useCallback(
    (from: string, to: string, promotion?: string): boolean => {
      const chess = new Chess(fen);
      const m = chess.move({
        from,
        to,
        promotion: promotion as "q" | "r" | "b" | "n" | undefined,
      });
      if (!m) return false;
      const uci = from + to + (m.promotion ?? "");
      setMoves((prev) => [...prev, { uci, san: m.san }]);
      setLastMove({ from, to });
      setFen(chess.fen());
      const next = getStatusAndResult(chess.fen());
      setStatus(next.status);
      setResult(next.result);
      return true;
    },
    [fen]
  );

  const startMlGame = useCallback(async () => {
    try {
      const res = await createGame({
        mode: "ml",
        you,
        fen: fenOverride.trim() || undefined,
      });
      setGameId(res.game_id);
      setFen(res.fen);
      setMoves(res.moves ?? []);
      const last = res.moves?.length ? res.moves[res.moves.length - 1] : null;
      setLastMove(last ? { from: last.uci.slice(0, 2), to: last.uci.slice(2, 4) } : null);
      setStatus(getStatusAndResult(res.fen).status);
      setResult(getStatusAndResult(res.fen).result);
      setUndoFen(null);
      setUndoMoves([]);
    } catch (e) {
      toast("ML backend unavailable. Start it with: python -m src.web.app", true);
      setGameId(null);
      setMlApiFailed(true);
    }
  }, [you, fenOverride, toast]);

  const runLocalBot = useCallback(
    (fenOverride?: string) => {
      if (mode === "ml") return;
      const currentFen = fenOverride ?? fen;
      const chess = new Chess(currentFen);
    if (chess.isGameOver()) return;
    const uci = mode === "heuristic" ? heuristicMove(chess) : randomMove(chess);
    if (!uci) return;
    const m = chess.move({
      from: uci.slice(0, 2) as "a1",
      to: uci.slice(2, 4) as "a1",
      promotion: (uci[4] as "q" | "r" | "b" | "n") || undefined,
    });
    if (!m) return;
    setMoves((prev) => [...prev, { uci, san: m.san }]);
    setLastMove({ from: m.from, to: m.to });
    setFen(chess.fen());
    const next = getStatusAndResult(chess.fen());
    setStatus(next.status);
    setResult(next.result);
    },
    [fen, mode]
  );

  const handleMove = useCallback(
    async (from: string, to: string, promotion?: string): Promise<boolean> => {
      const chess = new Chess(fen);
      const m = chess.move({
        from,
        to,
        promotion: promotion as "q" | "r" | "b" | "n" | undefined,
      });
      if (!m) {
        toast("Invalid move", true);
        return false;
      }
      const moveUci = from + to + (m.promotion ?? "");
      setUndoFen(fen);
      setUndoMoves([...moves]);
      applyLocalMove(from, to, promotion);

      if (mode === "ml" && gameId) {
        setBotThinking(true);
        try {
          const res = await sendMove({ game_id: gameId, move: moveUci });
          setFen(res.fen);
          setMoves((prev) => {
            const next = [...prev];
            if (res.bot_move_san && res.bot_move_uci) {
              next.push({
                uci: res.bot_move_uci,
                san: res.bot_move_san,
              });
            }
            return next;
          });
          if (res.bot_move_uci) {
            setLastMove({
              from: res.bot_move_uci.slice(0, 2),
              to: res.bot_move_uci.slice(2, 4),
            });
          }
          const next = getStatusAndResult(res.fen);
          setStatus(next.status);
          setResult(next.result);
        } catch (e) {
          toast("ML backend error. Is it running?", true);
        } finally {
          setBotThinking(false);
        }
      } else if (mode !== "ml") {
        setTimeout(() => runLocalBot(chess.fen()), BOT_DELAY_MS);
      }
      return true;
    },
    [fen, moves, mode, gameId, toast, applyLocalMove, runLocalBot]
  );

  const handlePromotionNeeded = useCallback((from: string, to: string) => {
    setPromotionPending({ from, to });
  }, []);

  const handlePromotionSelect = useCallback(
    async (piece: "q" | "r" | "b" | "n") => {
      if (!promotionPending) return;
      const { from, to } = promotionPending;
      setPromotionPending(null);
      const chess = new Chess(fen);
      const m = chess.move({ from, to, promotion: piece });
      if (!m) return;
      const moveUci = from + to + piece;
      setUndoFen(fen);
      setUndoMoves([...moves]);
      applyLocalMove(from, to, piece);

      if (mode === "ml" && gameId) {
        setBotThinking(true);
        try {
          const res = await sendMove({ game_id: gameId, move: moveUci });
          setFen(res.fen);
          setMoves((prev) => {
            const next = [...prev];
            if (res.bot_move_san && res.bot_move_uci) {
              next.push({ uci: res.bot_move_uci, san: res.bot_move_san });
            }
            return next;
          });
          if (res.bot_move_uci) {
            setLastMove({
              from: res.bot_move_uci.slice(0, 2),
              to: res.bot_move_uci.slice(2, 4),
            });
          }
          const next = getStatusAndResult(res.fen);
          setStatus(next.status);
          setResult(next.result);
        } catch (e) {
          toast("ML backend error. Is it running?", true);
        } finally {
          setBotThinking(false);
        }
      } else if (mode !== "ml") {
        setTimeout(() => runLocalBot(chess.fen()), BOT_DELAY_MS);
      }
    },
    [promotionPending, mode, fen, moves, gameId, applyLocalMove, runLocalBot, toast]
  );

  const handleReset = useCallback(() => {
    setGameId(null);
    setFen(fenOverride.trim() || START_FEN);
    setMoves([]);
    setLastMove(null);
    setStatus("ongoing");
    setResult(undefined);
    setUndoFen(null);
    setUndoMoves([]);
    setPromotionPending(null);
  }, [fenOverride]);

  const handleNewGame = useCallback(() => {
    if (mode === "ml") {
      setMlApiFailed(false);
      startMlGame();
      toast("New game started");
    } else {
      handleReset();
      toast("New game started");
    }
  }, [mode, handleReset, startMlGame, toast]);

  const handleUndo = useCallback(() => {
    if (undoFen == null) return;
    setFen(undoFen);
    setMoves(undoMoves);
    const last = undoMoves.length > 0 ? undoMoves[undoMoves.length - 1] : null;
    setLastMove(last ? { from: last.uci.slice(0, 2), to: last.uci.slice(2, 4) } : null);
    setUndoFen(null);
    setUndoMoves([]);
    setStatus("ongoing");
    setResult(undefined);
    toast("Undo (UI only)");
  }, [undoFen, undoMoves, toast]);

  const handleFlip = useCallback(() => {
    setBoardOrientation((o) => (o === "white" ? "black" : "white"));
  }, []);

  const [boardSize, setBoardSize] = useState(560);
  useEffect(() => {
    const update = () => setBoardSize(Math.min(560, window.innerWidth - 48));
    update();
    window.addEventListener("resize", update);
    return () => window.removeEventListener("resize", update);
  }, []);

  useEffect(() => {
    if (mode === "ml" && !gameId && !mlApiFailed) startMlGame();
  }, [mode, gameId, mlApiFailed, startMlGame]);

  return (
    <div className="min-h-screen flex flex-col bg-[hsl(var(--background))]">
      <header className="border-b border-[hsl(var(--border))] bg-[hsl(var(--card))] shadow-sm">
        <div className="mx-auto flex max-w-6xl items-center justify-between gap-4 px-4 py-3">
          <h1 className="text-lg font-semibold text-[hsl(var(--foreground))]">Chess Bot</h1>
          <div className="flex items-center gap-2">
            <span
              className={`rounded-full px-3 py-1 text-xs font-medium ${
                turn === "white" ? "bg-gray-200 text-gray-800" : "bg-gray-800 text-gray-200"
              }`}
            >
              {derivedStatus === "ongoing" && turn === "white" && "White to move"}
              {derivedStatus === "ongoing" && turn === "black" && "Black to move"}
              {derivedStatus === "check" && "Check"}
              {derivedStatus === "checkmate" && "Checkmate"}
              {derivedStatus === "stalemate" && "Stalemate"}
              {derivedStatus === "draw" && "Draw"}
            </span>
          </div>
        </div>
      </header>

      <main className="mx-auto flex w-full max-w-6xl flex-1 flex-col gap-4 p-4 md:flex-row md:items-start">
        <div className="flex flex-1 flex-col items-center md:min-w-0">
          <div className="relative flex justify-center w-full max-w-[min(100vw-2rem,560px)]">
            {botThinking && (
              <div className="absolute inset-0 z-20 flex items-center justify-center rounded-lg bg-black/20 text-sm font-medium">
                Bot thinking…
              </div>
            )}
            <ChessBoard
              fen={fen}
              orientation={boardOrientation}
              lastMove={lastMove}
              onMove={handleMove}
              onPromotionNeeded={handlePromotionNeeded}
              boardSize={boardSize}
              disabled={botThinking}
            />
          </div>
          <div className="mt-2 flex gap-2">
            <button
              onClick={handleFlip}
              className="rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))] px-3 py-1.5 text-sm hover:bg-[hsl(var(--muted))]/80"
            >
              Flip board
            </button>
            <button
              onClick={handleUndo}
              disabled={undoFen === null}
              className="rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))] px-3 py-1.5 text-sm hover:bg-[hsl(var(--muted))]/80 disabled:opacity-50"
            >
              Undo
            </button>
          </div>
        </div>

        <aside className="flex w-full flex-col gap-4 md:w-80 md:flex-shrink-0">
          <StatusBar status={derivedStatus} result={derivedResult} turn={turn} />
          <MoveList moves={moves} />
          <Controls
            mode={mode}
            you={you}
            fen={fenOverride}
            onModeChange={(m) => {
              if (mode === "ml" && m !== "ml") handleReset();
              if (m === "ml") setMlApiFailed(false);
              setMode(m);
            }}
            onYouChange={setYou}
            onFenChange={setFenOverride}
            onNewGame={handleNewGame}
            onReset={handleReset}
          />
        </aside>
      </main>

      <PromotionModal
        isOpen={promotionPending !== null}
        isWhite={turn === "white"}
        onSelect={handlePromotionSelect}
      />
    </div>
  );
}
