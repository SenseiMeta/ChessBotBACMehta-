"use client";

import { Button } from "@/components/ui/button";

const PROMO_WHITE = [
  { piece: "q" as const, sym: "\u2655" },
  { piece: "r" as const, sym: "\u2656" },
  { piece: "b" as const, sym: "\u2657" },
  { piece: "n" as const, sym: "\u2658" },
];
const PROMO_BLACK = [
  { piece: "q" as const, sym: "\u265B" },
  { piece: "r" as const, sym: "\u265C" },
  { piece: "b" as const, sym: "\u265D" },
  { piece: "n" as const, sym: "\u265E" },
];

type Props = {
  isOpen: boolean;
  isWhite: boolean;
  onSelect: (piece: "q" | "r" | "b" | "n") => void;
};

export function PromotionModal({ isOpen, isWhite, onSelect }: Props) {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50">
      <div className="rounded-xl border border-[hsl(var(--border))] bg-[hsl(var(--card))] p-6 shadow-xl">
        <p className="mb-4 text-sm font-medium text-[hsl(var(--muted-foreground))]">
          Choose promotion
        </p>
        <div className="flex gap-2">
          {(isWhite ? PROMO_WHITE : PROMO_BLACK).map(({ piece, sym }) => (
            <Button
              key={piece}
              variant="outline"
              size="lg"
              className="text-2xl"
              onClick={() => onSelect(piece)}
            >
              {sym}
            </Button>
          ))}
        </div>
      </div>
    </div>
  );
}
