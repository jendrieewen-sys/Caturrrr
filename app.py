import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Catur AI", page_icon="♟️", layout="centered")
st.markdown("<h2 style='text-align:center; margin-bottom:0;'>♟️ Catur AI</h2>", unsafe_allow_html=True)

game_html = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<script src="https://cloudflare.com"></script>
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; user-select: none; -webkit-user-select: none; }
  body { background: #1e1e24; color: #fff; font-family: Arial, sans-serif; display: flex; flex-direction: column; align-items: center; padding: 10px; }
  .controls { display: flex; gap: 8px; margin-bottom: 10px; align-items: center; flex-wrap: wrap; justify-content: center; }
  select, button { padding: 8px 12px; font-size: 14px; font-weight: bold; border-radius: 6px; border: none; cursor: pointer; }
  select { background: #2c2c35; color: #fff; border: 1px solid #555; }
  button { background: #4caf50; color: #fff; }
  button:active { transform: scale(0.97); }
  #status { margin-bottom: 10px; font-size: 15px; font-weight: bold; color: #ffeb3b; text-align: center; min-height: 20px; }
  #board { display: grid; grid-template-columns: repeat(8, 1fr); width: 100%; max-width: 380px; aspect-ratio: 1 / 1; border: 4px solid #4a3525; border-radius: 4px; overflow: hidden; }
  .sq { display: flex; justify-content: center; align-items: center; font-size: min(9vw, 38px); cursor: pointer; position: relative; }
  .light { background: #f0d9b5; }
  .dark { background: #b58863; }
  .selected { background: #7fc97f !important; }
  .last-move { background: rgba(255, 255, 50, 0.45) !important; }
  .hint::after { content: ""; width: 28%; height: 28%; background: rgba(0, 0, 0, 0.28); border-radius: 50%; position: absolute; }
  .w-piece { color: #ffffff; text-shadow: 0 1px 3px #000, 0 0 2px #000; }
  .b-piece { color: #111111; text-shadow: 0 1px 1px rgba(255,255,255,0.4); }
</style>
</head>
<body>

<div class="controls">
  <select id="difficulty" onchange="resetGame()">
    <option value="easy">Mode: Easy</option>
    <option value="medium" selected>Mode: Medium</option>
    <option value="hard">Mode: Hard</option>
  </select>
  <button onclick="resetGame()">Main Ulang</button>
</div>

<div id="status">Giliran Anda (Putih)</div>
<div id="board"></div>

<script>
const game = new Chess();
const boardEl = document.getElementById("board");
const statusEl = document.getElementById("status");
let selectedSq = null;
let validMoves = [];
let lastMove = null;
let aiThinking = false;

const glyphs = {
  p: "♟", r: "♜", n: "♞", b: "♝", q: "♛", k: "♚",
  P: "♙", R: "♖", N: "♘", B: "♗", Q: "♕", K: "♔"
};

const pieceVal = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 20000 };

function evaluateBoard(g) {
  let total = 0;
  const b = g.board();
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      const p = b[r][c];
      if (p) {
        const val = pieceVal[p.type] + (p.type === 'p' ? (p.color === 'w' ? (6 - r) * 10 : (r - 1) * 10) : 0);
        total += (p.color === 'w' ? val : -val);
      }
    }
  }
  return total;
}

function minimax(g, depth, alpha, beta, isMax) {
  if (depth === 0 || g.game_over()) return evaluateBoard(g);
  const moves = g.moves();
  if (isMax) {
    let best = -99999;
    for (let m of moves) {
      g.move(m);
      best = Math.max(best, minimax(g, depth - 1, alpha, beta, false));
      g.undo();
      alpha = Math.max(alpha, best);
      if (beta <= alpha) break;
    }
    return best;
  } else {
    let best = 99999;
    for (let m of moves) {
      g.move(m);
      best = Math.min(best, minimax(g, depth - 1, alpha, beta, true));
      g.undo();
      beta = Math.min(beta, best);
      if (beta <= alpha) break;
    }
    return best;
  }
}

function makeAIMove() {
  if (game.game_over()) return;
  const mode = document.getElementById("difficulty").value;
  const moves = game.moves({ verbose: true });
  if (moves.length === 0) return;

  let chosenMove = null;

  if (mode === "easy") {
    chosenMove = moves[Math.floor(Math.random() * moves.length)];
  } else {
    const depth = mode === "medium" ? 2 : 3;
    let bestVal = 99999;
    moves.sort(() => Math.random() - 0.5);
    for (let m of moves) {
      game.move(m);
      const val = minimax(game, depth - 1, -100000, 100000, true);
      game.undo();
      if (val < bestVal) {
        bestVal = val;
        chosenMove = m;
      }
    }
  }

  if (chosenMove) {
    game.move(chosenMove);
    lastMove = { from: chosenMove.from, to: chosenMove.to };
  }
  aiThinking = false;
  updateStatus();
  renderBoard();
}

function updateStatus() {
  if (game.in_checkmate()) {
    statusEl.innerText = game.turn() === "w" ? "SKAKMAT! Anda Kalah 😢" : "SKAKMAT! Anda Menang! 🏆";
  } else if (game.in_draw() || game.in_stalemate()) {
    statusEl.innerText = "Permainan Seri (Draw)!";
  } else if (aiThinking) {
    statusEl.innerText = "Komputer sedang berpikir...";
  } else {
    statusEl.innerText = (game.in_check() ? "SKAK! " : "") + "Giliran Anda (Putih)";
  }
}

function onSquareClick(sq) {
  if (aiThinking || game.game_over() || game.turn() !== "w") return;

  const move = validMoves.find(m => m.to === sq);
  if (move) {
    game.move({ from: selectedSq, to: sq, promotion: "q" });
    lastMove = { from: selectedSq, to: sq };
    selectedSq = null;
    validMoves = [];
    aiThinking = true;
    updateStatus();
    renderBoard();
    setTimeout(makeAIMove, 200);
    return;
  }

  const piece = game.get(sq);
  if (piece && piece.color === "w") {
    selectedSq = sq;
    validMoves = game.moves({ square: sq, verbose: true });
  } else {
    selectedSq = null;
    validMoves = [];
  }
  renderBoard();
}

function renderBoard() {
  boardEl.innerHTML = "";
  const board = game.board();
  const files = ["a", "b", "c", "d", "e", "f", "g", "h"];

  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      const sqName = files[c] + (8 - r);
      const cell = document.createElement("div");
      cell.className = "sq " + ((r + c) % 2 === 0 ? "light" : "dark");

      if (selectedSq === sqName) cell.classList.add("selected");
      if (lastMove && (lastMove.from === sqName || lastMove.to === sqName)) cell.classList.add("last-move");
      if (validMoves.some(m => m.to === sqName)) cell.classList.add("hint");

      const p = board[r][c];
      if (p) {
        const key = p.color === "w" ? p.type.toUpperCase() : p.type;
        const span = document.createElement("span");
        span.className = p.color === "w" ? "w-piece" : "b-piece";
        span.innerText = glyphs[key];
        cell.appendChild(span);
      }

      cell.onclick = () => onSquareClick(sqName);
      boardEl.appendChild(cell);
    }
  }
}

function resetGame() {
  game.reset();
  selectedSq = null;
  validMoves = [];
  lastMove = null;
  aiThinking = false;
  updateStatus();
  renderBoard();
}

renderBoard();
</script>
</body>
</html>"""

components.html(game_html, height=620)
