const API_BASE = "http://127.0.0.1:8000";
let gameId = null;
let board = null;
let game = null;
let config = null;

function setStatus(msg) {
  document.getElementById("status").textContent = msg;
}

function updateBoard(fen) {
  if (!config) return;
  config.position = fen;
  if (game) game.load(fen);
}

function updateMoveList(moves) {
  const el = document.getElementById("moveList");
  if (!moves || moves.length === 0) {
    el.textContent = "";
    return;
  }
  el.textContent = "Moves: " + moves.map(m => m.san || m.uci).join(" ");
}

async function newGame() {
  const mode = document.getElementById("mode").value;
  const you = document.getElementById("you").value;
  const fen = document.getElementById("fen").value.trim() || undefined;
  try {
    const r = await fetch(API_BASE + "/new_game", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ mode, you, fen }),
    });
    if (!r.ok) throw new Error(await r.text());
    const data = await r.json();
    gameId = data.game_id;
    updateBoard(data.fen);
    updateMoveList([]);
    setStatus(`Your turn: ${you}. Mode: ${mode}. ${data.status}`);
    document.getElementById("moveInput").value = "";
  } catch (e) {
    setStatus("Error: " + e.message);
  }
}

async function sendMove(moveStr) {
  if (!gameId || !moveStr) return;
  try {
    const r = await fetch(API_BASE + "/move", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ game_id: gameId, move: moveStr }),
    });
    if (!r.ok) {
      const err = await r.json().catch(() => ({ detail: await r.text() }));
      setStatus("Error: " + (err.detail || "Invalid move"));
      return;
    }
    const data = await r.json();
    updateBoard(data.fen);
    setStatus(data.status + (data.result ? " — " + data.result : ""));
    const moves = await getState();
    updateMoveList(moves && moves.moves ? moves.moves : []);
    if (data.bot_move_san) {
      setStatus(data.status + " — Bot played: " + data.bot_move_san + (data.result ? " — " + data.result : ""));
    }
    document.getElementById("moveInput").value = "";
  } catch (e) {
    setStatus("Error: " + e.message);
  }
}

async function getState() {
  if (!gameId) return null;
  const r = await fetch(API_BASE + "/state/" + gameId);
  if (!r.ok) return null;
  return r.json();
}

function onDrop(source, target, piece) {
  const uci = source + target;
  let promotion = "";
  const p = piece.toUpperCase();
  if (p === "P" && (target[1] === "8" || target[1] === "1")) promotion = "q";
  sendMove(uci + promotion);
}

function onSnapEnd() {
  if (board) board.position(config.position);
}

document.addEventListener("DOMContentLoaded", function () {
  game = new Chess();
  config = {
    draggable: true,
    position: "start",
    pieceTheme: "https://cdnjs.cloudflare.com/ajax/libs/chessboard-js/1.0.0/img/chesspieces/wikipedia/{piece}.png",
    onDrop: onDrop,
    onSnapEnd: onSnapEnd,
  };
  board = ChessBoard("board", config);

  document.getElementById("newGame").addEventListener("click", newGame);
  document.getElementById("submitMove").addEventListener("click", function () {
    const moveStr = document.getElementById("moveInput").value.trim();
    if (moveStr) sendMove(moveStr);
  });
  document.getElementById("moveInput").addEventListener("keydown", function (e) {
    if (e.key === "Enter") {
      const moveStr = document.getElementById("moveInput").value.trim();
      if (moveStr) sendMove(moveStr);
    }
  });

  setStatus("Click New Game to start.");
});
