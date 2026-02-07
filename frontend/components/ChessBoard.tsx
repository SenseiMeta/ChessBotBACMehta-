"use client";

import { useCallback, useRef, useState } from "react";
import { Chess } from "chess.js";
import { cn } from "@/lib/utils";

const PIECES: Record<string, string> = {
  wK: "\u2654",
  wQ: "\u2655",
  wR: "\u2656",
  wB: "\u2657",
  wN: "\u2658",
  wP: "\u2659",
  bK: "\u265A",
  bQ: "\u265B",
  bR: "\u265C",
  bB: "\u265D",
  bN: "\u265E",
  bP: "\u265F",
};

function getSquare(orientation: "white" | "black", row: number, col: number): string {
  const file = String.fromCharCode(97 + col);
  const rank = orientation === "white" ? 8 - row : row + 1;
  return file + rank;
}

function getRowCol(orientation: "white" | "black", square: string): { row: number; col: number } {
  const file = square.charCodeAt(0) - 97;
  const rank = parseInt(square[1], 10);
  const row = orientation === "white" ? 8 - rank : rank - 1;
  return { row, col: file };
}

type Props = {
  fen: string;
  orientation: "white" | "black";
  lastMove: { from: string; to: string } | null;
  onMove: (from: string, to: string, promotion?: string) => boolean | Promise<boolean>;
  onPromotionNeeded?: (from: string, to: string) => void;
  boardSize?: number;
  disabled?: boolean;
};

export function ChessBoard({
  fen,
  orientation,
  lastMove,
  onMove,
  onPromotionNeeded,
  boardSize = 560,
  disabled = false,
}: Props) {
  const boardRef = useRef<HTMLDivElement>(null);
  const [selected, setSelected] = useState<string | null>(null);
  const [dragging, setDragging] = useState<string | null>(null);
  const [dragPos, setDragPos] = useState<{ x: number; y: number } | null>(null);

  const chess = new Chess(fen);
  const board = chess.board();
  const inCheck = chess.inCheck();
  const kingSquare = inCheck
    ? (() => {
        const turn = chess.turn();
        for (let r = 0; r < 8; r++) {
          for (let c = 0; c < 8; c++) {
            const sq = getSquare(orientation, r, c);
            const piece = chess.get(sq as "a1");
            if (piece && piece.type === "k" && piece.color === turn) return sq;
          }
        }
        return null;
      })()
    : null;

  const legalMoves: string[] = selected
    ? chess.moves({ square: selected as "a1", verbose: true }).map((m) => m.to)
    : [];

  const handlePointerDown = useCallback(
    (e: React.PointerEvent, square: string) => {
      e.preventDefault();
      if (disabled) return;
      const piece = chess.get(square as "a1");
      if (!piece) return;
      const turn = piece.color === "w" ? "white" : "black";
      const currentTurn = chess.turn() === "w" ? "white" : "black";
      if (turn !== currentTurn) return;
      setSelected(square);
      setDragging(square);
      setDragPos({ x: e.clientX, y: e.clientY });
      (e.target as HTMLElement).setPointerCapture?.(e.pointerId);
    },
    [fen, disabled]
  );

  const handlePointerMove = useCallback(
    (e: React.PointerEvent) => {
      if (e.buttons !== 1) return;
      if (dragging) setDragPos({ x: e.clientX, y: e.clientY });
    },
    [dragging]
  );

  const handlePointerUp = useCallback(
    (e: React.PointerEvent) => {
      (e.target as HTMLElement).releasePointerCapture?.(e.pointerId);
      const from = dragging;
      setDragging(null);
      setDragPos(null);
      if (!from) return;

      const el = boardRef.current;
      if (!el) {
        setSelected(null);
        return;
      }
      const rect = el.getBoundingClientRect();
      const x = e.clientX - rect.left;
      const y = e.clientY - rect.top;
      const size = rect.width / 8;
      const col = Math.floor(x / size);
      const row = Math.floor(y / size);
      if (row >= 0 && row < 8 && col >= 0 && col < 8) {
        const to = getSquare(orientation, row, col);
        if (to !== from && legalMoves.includes(to)) {
          const piece = chess.get(from as "a1");
          const isPromotion =
            piece?.type === "p" &&
            ((piece.color === "w" && to[1] === "8") || (piece.color === "b" && to[1] === "1"));
          if (isPromotion && onPromotionNeeded) {
            setSelected(null);
            onPromotionNeeded(from, to);
            return;
          }
          const ok = onMove(from, to, isPromotion ? "q" : undefined);
          if (!ok) setSelected(from);
          else setSelected(null);
          return;
        }
      }
      setSelected(null);
    },
    [dragging, orientation, legalMoves, onMove, onPromotionNeeded, fen]
  );

  const handlePointerLeave = useCallback(() => {
    setDragPos(null);
  }, []);

  const squareSize = boardSize / 8;

  return (
    <div
      ref={boardRef}
      className="relative select-none touch-none"
      style={{ width: boardSize, height: boardSize }}
      onPointerMove={handlePointerMove}
      onPointerUp={handlePointerUp}
      onPointerLeave={handlePointerLeave}
      onPointerCancel={handlePointerUp}
    >
      <div
        className="grid grid-cols-8 gap-0 rounded-lg overflow-hidden border-2 border-gray-700 shadow-lg"
        style={{ width: boardSize, height: boardSize }}
      >
        {[0, 1, 2, 3, 4, 5, 6, 7].map((row) =>
          [0, 1, 2, 3, 4, 5, 6, 7].map((col) => {
            const square = getSquare(orientation, row, col);
            const isLight = (row + col) % 2 === 0;
            const piece = board[orientation === "white" ? row : 7 - row][col];
            const pieceKey = piece ? (piece.color === "w" ? "w" : "b") + piece.type.toUpperCase() : null;
            const isSelected = selected === square;
            const isLegal = legalMoves.includes(square);
            const isLastFrom = lastMove?.from === square;
            const isLastTo = lastMove?.to === square;
            const isCheck = kingSquare === square;

            return (
              <div
                key={square}
                data-square={square}
                className={cn(
                  "relative flex items-center justify-center",
                  isLight ? "bg-[var(--light-square)]" : "bg-[var(--dark-square)]"
                )}
                style={{ width: squareSize, height: squareSize }}
              >
                {(isLastFrom || isLastTo) && (
                  <div
                    className="absolute inset-0 opacity-70"
                    style={{ backgroundColor: "var(--last-move)" }}
                  />
                )}
                {isCheck && (
                  <div
                    className="absolute inset-0 opacity-80"
                    style={{ backgroundColor: "var(--check)" }}
                  />
                )}
                {isSelected && (
                  <div
                    className="absolute inset-0 opacity-60"
                    style={{ backgroundColor: "var(--highlight)" }}
                  />
                )}
                {isLegal && !piece && (
                  <div
                    className="absolute inset-[30%] rounded-full opacity-50 bg-gray-600"
                    style={{ minWidth: 8, minHeight: 8 }}
                  />
                )}
                {isLegal && piece && (
                  <div
                    className="absolute inset-0 opacity-40"
                    style={{ backgroundColor: "var(--highlight)" }}
                  />
                )}
                {pieceKey && (
                  <div
                    className={cn(
                      "absolute flex items-center justify-center cursor-grab active:cursor-grabbing z-10",
                      dragging === square && "opacity-30"
                    )}
                    style={{
                      width: squareSize,
                      height: squareSize,
                      fontSize: squareSize * 0.75,
                      lineHeight: 1,
                    }}
                    onPointerDown={(e) => handlePointerDown(e, square)}
                  >
                    {PIECES[pieceKey]}
                  </div>
                )}
              </div>
            );
          })
        )}
      </div>
      {dragging && dragPos && (
        <div
          className="pointer-events-none fixed z-50 flex items-center justify-center"
          style={{
            left: dragPos.x - squareSize / 2,
            top: dragPos.y - squareSize / 2,
            width: squareSize,
            height: squareSize,
            fontSize: squareSize * 0.75,
          }}
        >
          {(() => {
            const piece = chess.get(dragging as "a1");
            if (!piece) return null;
            const key = (piece.color === "w" ? "w" : "b") + piece.type.toUpperCase();
            return PIECES[key];
          })()}
        </div>
      )}
    </div>
  );
}
