# Chess Bot — Next.js frontend

Next.js 14 (App Router) + TypeScript + Tailwind + chess UI. Connects to the FastAPI backend.

## Setup

```bash
cd frontend
npm install
cp .env.local.example .env.local
# Edit .env.local: NEXT_PUBLIC_BACKEND_URL=http://127.0.0.1:8000
```

## Run

1. Start the backend: `cd .. && python -m uvicorn src.web.app:app --reload --port 8000`
2. Start the frontend: `npm run dev`
3. Open http://localhost:3000

## Features

- Big chessboard (Unicode pieces, no CDN), drag-and-drop only
- Right sidebar: move list, status, controls (mode, color, FEN, New Game, Reset)
- Top bar: title, turn pill, New Game
- Promotion modal (Q/R/B/N)
- Flip board, Undo (UI-only one ply), toasts, loading states
- Backend is authoritative; failed moves snap back and show error toast
