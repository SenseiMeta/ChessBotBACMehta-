"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

type Mode = "random" | "heuristic" | "ml";
type You = "white" | "black";

type Props = {
  mode: Mode;
  you: You;
  fen: string;
  onModeChange: (m: Mode) => void;
  onYouChange: (y: You) => void;
  onFenChange: (f: string) => void;
  onNewGame: () => void;
  onReset: () => void;
};

export function Controls({
  mode,
  you,
  fen,
  onModeChange,
  onYouChange,
  onFenChange,
  onNewGame,
  onReset,
}: Props) {
  const [advancedOpen, setAdvancedOpen] = useState(false);
  const [fenInput, setFenInput] = useState(fen);

  return (
    <Card className="w-full">
      <CardHeader className="pb-2">
        <CardTitle className="text-base">Controls</CardTitle>
      </CardHeader>
      <CardContent className="space-y-3">
        <div className="grid grid-cols-2 gap-2">
          <label className="text-xs font-medium text-[hsl(var(--muted-foreground))]">
            Bot mode
          </label>
          <select
            value={mode}
            onChange={(e) => onModeChange(e.target.value as Mode)}
            className="rounded-lg border border-[hsl(var(--border))] bg-transparent px-2 py-1.5 text-sm"
          >
            <option value="ml">ML (trained policy)</option>
            <option value="heuristic">Heuristic</option>
            <option value="random">Random</option>
          </select>
          {mode === "ml" && (
            <span className="col-span-2 text-xs text-[hsl(var(--muted-foreground))]">
              Requires backend: python -m src.web.app
            </span>
          )}
          <label className="text-xs font-medium text-[hsl(var(--muted-foreground))]">
            Your color
          </label>
          <select
            value={you}
            onChange={(e) => onYouChange(e.target.value as You)}
            className="rounded-lg border border-[hsl(var(--border))] bg-transparent px-2 py-1.5 text-sm"
          >
            <option value="white">White</option>
            <option value="black">Black</option>
          </select>
        </div>
        <div className="flex gap-2">
          <Button onClick={onNewGame} className="flex-1">
            New Game
          </Button>
          <Button variant="outline" size="sm" onClick={onReset}>
            Reset
          </Button>
        </div>
        <div>
          <button
            type="button"
            onClick={() => setAdvancedOpen((o) => !o)}
            className="text-xs text-[hsl(var(--muted-foreground))] hover:underline"
          >
            {advancedOpen ? "Hide" : "Advanced"} (FEN)
          </button>
          {advancedOpen && (
            <div className="mt-2 space-y-1">
              <Input
                placeholder="Start FEN (optional)"
                value={fenInput}
                onChange={(e) => setFenInput(e.target.value)}
                onBlur={() => onFenChange(fenInput)}
                className="text-xs"
              />
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
