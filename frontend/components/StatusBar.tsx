"use client";

import { cn } from "@/lib/utils";

type Props = {
  status: string;
  result?: string;
  turn?: "white" | "black";
  className?: string;
};

export function StatusBar({ status, result, turn, className }: Props) {
  const statusLabel =
    result ?? (status === "ongoing"
      ? turn === "white"
        ? "White to move"
        : "Black to move"
      : status === "check"
        ? "Check"
        : status === "checkmate"
          ? "Checkmate"
          : status === "stalemate"
            ? "Stalemate"
            : status === "draw"
              ? "Draw"
              : status);

  return (
    <div
      className={cn(
        "rounded-lg border border-[hsl(var(--border))] bg-[hsl(var(--muted))]/50 px-3 py-2 text-sm font-medium text-[hsl(var(--foreground))]",
        className
      )}
    >
      {statusLabel}
    </div>
  );
}
