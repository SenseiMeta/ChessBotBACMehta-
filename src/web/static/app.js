const API_BASE = "http://127.0.0.1:8000";

let gameId = null;
let boardUI = null;
let chess = null;
let myColor = "white";

function setStatus(msg) {
  document.getElementById("status").textContent = msg;
}
function setTurnPill(msg) {
  document.getElementById("turnPill").textContent = msg;
}

function renderMoves(moves) {
  const el = document.getElementById("moveList");
  if (!moves || moves.length === 0) {
    el.textContent = "";
    return;
  }
  let out = "";
  for (let i = 0; i < moves.length; i += 2) {
    const w = moves[i] ? (moves[i].san || moves[i].uci) : "";
    const b = moves[i + 1] ? (moves[i + 1].san || moves[i + 1].uci) : "";
    out += `${(i / 2) + 1}. ${w} ${b}\n`;
  }
  el.textContent = out.trim();
}

function updateBoard(fen) {
  chess.load(fen);
  boardUI.position(fen, false);
  const turn = (chess.turn() === "w") ? "White" : "Black";
  setTurnPill(`${turn} to move`);
}

function isMyTurn() {
  const turn = chess.turn(); // 'w' or 'b'
  return (myColor === "white" && turn === "w") || (myColor === "black" && turn === "b");
}

async function getState() {
  if (!gameId) return null;
  const r = await fetch(API_BASE + "/state/" + gameId);
  if (!r.ok) return null;
  return r.json();
}

async function newGame() {
  const mode = document.getElementById("mode").value;
  const you = document.getElementById("you").value;

  myColor = you;
  setStatus("Starting new game...");

  try {
    const r = await fetch(API_BASE + "/new_game", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode, you }),
    });
    if (!r.ok) throw new Error(await r.text());

    const data = await r.json();
    gameId = data.game_id;

    // orientation
    boardUI.orientation(myColor);

    updateBoard(data.fen);

    const st = await getState();
    if (st && st.moves) renderMoves(st.moves);

    setStatus(data.status + ` | mode=${mode} | you=${you}`);
  } catch (e) {
    setStatus("Error: " + e.message);
  }
}

// promotion helper: returns 'q','r','b','n'
function pickPromotion() {
  const ans = prompt("Promote to (q, r, b, n)?", "q");
  const c = (ans || "q").toLowerCase().trim();
  if (["q","r","b","n"].includes(c)) return c;
  return "q";
}

async function sendMoveUCI(uci, prevFen) {
  try {
    const r = await fetch(API_BASE + "/move", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ game_id: gameId, move: uci }),
    });

    if (!r.ok) {
      let msg = "Move rejected";
      try {
        const err = await r.json();
        msg = err.detail || msg;
      } catch (_) {
        msg = await r.text();
      }
      // revert UI
      updateBoard(prevFen);
      setStatus("Error: " + msg);
      return;
    }

    const data = await r.json();
    updateBoard(data.fen);

    const st = await getState();
    if (st && st.moves) renderMoves(st.moves);

    if (data.bot_move_san) {
      setStatus(`${data.status} | Bot: ${data.bot_move_san}` + (data.result ? ` | ${data.result}` : ""));
    } else {
      setStatus(data.status + (data.result ? ` | ${data.result}` : ""));
    }
  } catch (e) {
    updateBoard(prevFen);
    setStatus("Error: " + e.message);
  }
}

// Drag/drop handler
function onDrop(source, target, piece) {
  if (!gameId) {
    setStatus("Click “New Game” first.");
    return "snapback";
  }
  if (!isMyTurn()) {
    setStatus("Not your turn.");
    return "snapback";
  }

  const prevFen = chess.fen();

  // Try making the move locally first (fast legality check)
  let moveObj = { from: source, to: target };

  // Detect promotion: pawn moved to last rank
  const movingPiece = piece ? piece.toLowerCase() : "";
  const isPawn = movingPiece.endsWith("p");
  if (isPawn && (target.endsWith("8") || target.endsWith("1"))) {
    moveObj.promotion = pickPromotion();
  }

  const attempted = chess.move(moveObj);
  if (attempted === null) {
    return "snapback";
  }

  // Update the board immediately for a smooth feel
  boardUI.position(chess.fen(), false);

  // Send to backend using UCI (source+target+promo)
  let uci = source + target;
  if (moveObj.promotion) uci += moveObj.promotion;

  // Server is authoritative; it will return updated fen including bot reply
  sendMoveUCI(uci, prevFen);

  // Keep the drop (we already updated position)
  return;
}

document.addEventListener("DOMContentLoaded", function () {
  chess = new Chess();

  boardUI = ChessBoard("board", {
    draggable: true,
    position: "start",
    orientation: "white",
    // Use LOCAL pieces so they always show:
    pieceTheme: "/static/img/chesspieces/wikipedia/{piece}.png",
    onDrop: onDrop,
  });

  document.getElementById("newGame").addEventListener("click", newGame);

  setTurnPill("—");
  setStatus("Click “New Game” to start.");
});
