"use client";

import { cn } from "@/lib/utils";

type Move = { uci: string; san: string };

type Props = {
  moves: Move[];
  className?: string;
};

export function MoveList({ moves, className }: Props) {
  const pairs: { w?: string; b?: string }[] = [];
  let current: { w?: string; b?: string } = {};
  let moveNumber = 1;
  for (let i = 0; i < moves.length; i++) {
    if (i % 2 === 0) {
      current = { w: moves[i].san };
      if (i === moves.length - 1) {
        pairs.push(current);
      }
    } else {
      current.b = moves[i].san;
      pairs.push(current);
      moveNumber++;
    }
  }

  return (
    <div className={cn("space-y-1 overflow-y-auto max-h-48", className)}>
      <p className="text-xs font-medium text-[hsl(var(--muted-foreground))]">Moves</p>
      <div className="flex flex-wrap gap-x-3 gap-y-0.5 text-sm">
        {pairs.map((p, i) => (
          <span key={i} className="text-[hsl(var(--foreground))]">
            {i + 1}. {p.w ?? ""} {p.b ?? ""}
          </span>
        ))}
        {moves.length === 0 && (
          <span className="text-[hsl(var(--muted-foreground))]">—</span>
        )}
      </div>
    </div>
  );
}
