import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Catur AI", page_icon="♟️", layout="centered")
st.markdown("<h2 style='text-align:center; margin-bottom:0;'>♟️ Catur AI</h2>", unsafe_allow_html=True)

game_html = """<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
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
  .sq { display: flex; justify-content: center; align-items: center; font-size: min(9.5vw, 40px); cursor: pointer; position: relative; }
  .light { background: #f0d9b5; }
  .dark { background: #b58863; }
  .selected { background: #7fc97f !important; }
  .last-move { background: rgba(255, 255, 50, 0.45) !important; }
  .hint::after { content: ""; width: 28%; height: 28%; background: rgba(0, 0, 0, 0.3); border-radius: 50%; position: absolute; }
  .w-piece { color: #ffffff; text-shadow: 0 2px 3px #000, 0 0 2px #000; }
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
const boardEl = document.getElementById("board");
const statusEl = document.getElementById("status");

const glyphs = {
  p: "♟", r: "♜", n: "♞", b: "♝", q: "♛", k: "♚",
  P: "♙", R: "♖", N: "♘", B: "♗", Q: "♕", K: "♔"
};
const vals = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 20000 };

let board = [];
let turn = "w";
let selected = null;
let validMoves = [];
let lastMove = null;
let gameOver = false;
let aiThinking = false;

function initBoard() {
  board = [
    ["r","n","b","q","k","b","n","r"],
    ["p","p","p","p","p","p","p","p"],
    ["","","","","","","",""],
    ["","","","","","","",""],
    ["","","","","","","",""],
    ["","","","","","","",""],
    ["P","P","P","P","P","P","P","P"],
    ["R","N","B","Q","K","B","N","R"]
  ];
}

function isWhite(p) { return p && p === p.toUpperCase(); }
function isBlack(p) { return p && p === p.toLowerCase(); }
function colorOf(p) { return !p ? null : (isWhite(p) ? "w" : "b"); }
function inBounds(r, c) { return r >= 0 && r < 8 && c >= 0 && c < 8; }

function getPseudoMoves(b, r, c) {
  const p = b[r][c];
  if (!p) return [];
  const col = colorOf(p);
  const type = p.toLowerCase();
  const moves = [];

  const addSlide = (dirs) => {
    for (let [dr, dc] of dirs) {
      let nr = r + dr, nc = c + dc;
      while (inBounds(nr, nc)) {
        if (!b[nr][nc]) {
          moves.push({ fr: r, fc: c, tr: nr, tc: nc });
        } else {
          if (colorOf(b[nr][nc]) !== col) moves.push({ fr: r, fc: c, tr: nr, tc: nc });
          break;
        }
        nr += dr; nc += dc;
      }
    }
  };

  if (type === "p") {
    const dir = col === "w" ? -1 : 1;
    const startRow = col === "w" ? 6 : 1;
    if (inBounds(r + dir, c) && !b[r + dir][c]) {
      moves.push({ fr: r, fc: c, tr: r + dir, tc: c });
      if (r === startRow && !b[r + dir * 2][c]) {
        moves.push({ fr: r, fc: c, tr: r + dir * 2, tc: c });
      }
    }
    for (let dc of [-1, 1]) {
      if (inBounds(r + dir, c + dc) && b[r + dir][c + dc] && colorOf(b[r + dir][c + dc]) !== col) {
        moves.push({ fr: r, fc: c, tr: r + dir, tc: c + dc });
      }
    }
  } else if (type === "n") {
    for (let [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) {
      let nr = r + dr, nc = c + dc;
      if (inBounds(nr, nc) && colorOf(b[nr][nc]) !== col) moves.push({ fr: r, fc: c, tr: nr, tc: nc });
    }
  } else if (type === "b") {
    addSlide([[-1,-1],[-1,1],[1,-1],[1,1]]);
  } else if (type === "r") {
    addSlide([[-1,0],[1,0],[0,-1],[0,1]]);
  } else if (type === "q") {
    addSlide([[-1,-1],[-1,1],[1,-1],[1,1],[-1,0],[1,0],[0,-1],[0,1]]);
  } else if (type === "k") {
    for (let dr = -1; dr <= 1; dr++) {
      for (let dc = -1; dc <= 1; dc++) {
        if (dr === 0 && dc === 0) continue;
        let nr = r + dr, nc = c + dc;
        if (inBounds(nr, nc) && colorOf(b[nr][nc]) !== col) moves.push({ fr: r, fc: c, tr: nr, tc: nc });
      }
    }
  }
  return moves;
}

function applyMoveCopy(b, m) {
  const nb = b.map(row => row.slice());
  let piece = nb[m.fr][m.fc];
  if (piece === "P" && m.tr === 0) piece = "Q";
  if (piece === "p" && m.tr === 7) piece = "q";
  nb[m.tr][m.tc] = piece;
  nb[m.fr][m.fc] = "";
  return nb;
}

function isKingInCheck(b, col) {
  const kingChar = col === "w" ? "K" : "k";
  let kr = -1, kc = -1;
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      if (b[r][c] === kingChar) { kr = r; kc = c; }
    }
  }
  if (kr === -1) return true;
  const opp = col === "w" ? "b" : "w";
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      if (colorOf(b[r][c]) === opp) {
        const pm = getPseudoMoves(b, r, c);
        if (pm.some(m => m.tr === kr && m.tc === kc)) return true;
      }
    }
  }
  return false;
}

function getAllLegalMoves(b, col) {
  let legal = [];
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      if (colorOf(b[r][c]) === col) {
        for (let m of getPseudoMoves(b, r, c)) {
          const nb = applyMoveCopy(b, m);
          if (!isKingInCheck(nb, col)) legal.push(m);
        }
      }
    }
  }
  return legal;
}

function evaluate(b) {
  let score = 0;
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      const p = b[r][c];
      if (!p) continue;
      const t = p.toLowerCase();
      let v = vals[t];
      if (t === "p") v += isWhite(p) ? (6 - r) * 10 : (r - 1) * 10;
      score += isWhite(p) ? v : -v;
    }
  }
  return score;
}

function minimax(b, depth, alpha, beta, isMax) {
  const col = isMax ? "w" : "b";
  const moves = getAllLegalMoves(b, col);
  if (depth === 0 || moves.length === 0) {
    if (moves.length === 0) {
      if (isKingInCheck(b, col)) return isMax ? -90000 - depth : 90000 + depth;
      return 0;
    }
    return evaluate(b);
  }
  if (isMax) {
    let best = -999999;
    for (let m of moves) {
      best = Math.max(best, minimax(applyMoveCopy(b, m), depth - 1, alpha, beta, false));
      alpha = Math.max(alpha, best);
      if (beta <= alpha) break;
    }
    return best;
  } else {
    let best = 999999;
    for (let m of moves) {
      best = Math.min(best, minimax(applyMoveCopy(b, m), depth - 1, alpha, beta, true));
      beta = Math.min(beta, best);
      if (beta <= alpha) break;
    }
    return best;
  }
}

function makeAIMove() {
  const moves = getAllLegalMoves(board, "b");
  if (moves.length === 0) { checkGameState(); return; }
  const mode = document.getElementById("difficulty").value;
  let chosen = null;

  if (mode === "easy") {
    chosen = moves[Math.floor(Math.random() * moves.length)];
  } else {
    const depth = mode === "medium" ? 2 : 3;
    let bestVal = 999999;
    moves.sort(() => Math.random() - 0.5);
    for (let m of moves) {
      const val = minimax(applyMoveCopy(board, m), depth - 1, -1000000, 1000000, true);
      if (val < bestVal) { bestVal = val; chosen = m; }
    }
  }

  if (chosen) {
    board = applyMoveCopy(board, chosen);
    lastMove = chosen;
  }
  turn = "w";
  aiThinking = false;
  checkGameState();
  renderBoard();
}

function checkGameState() {
  const moves = getAllLegalMoves(board, turn);
  const inCheck = isKingInCheck(board, turn);
  if (moves.length === 0) {
    gameOver = true;
    if (inCheck) {
      statusEl.innerText = turn === "w" ? "SKAKMAT! Anda Kalah 😢" : "SKAKMAT! Anda Menang! 🏆";
    } else {
      statusEl.innerText = "Permainan Seri (Stalemate)!";
    }
  } else if (aiThinking) {
    statusEl.innerText = "Komputer sedang berpikir...";
  } else {
    statusEl.innerText = (inCheck ? "SKAK! " : "") + "Giliran Anda (Putih)";
  }
}

function onCellClick(r, c) {
  if (gameOver || aiThinking || turn !== "w") return;

  const move = validMoves.find(m => m.tr === r && m.tc === c);
  if (move) {
    board = applyMoveCopy(board, move);
    lastMove = move;
    selected = null;
    validMoves = [];
    turn = "b";
    aiThinking = true;
    checkGameState();
    renderBoard();
    setTimeout(makeAIMove, 150);
    return;
  }

  if (isWhite(board[r][c])) {
    selected = { r, c };
    validMoves = getAllLegalMoves(board, "w").filter(m => m.fr === r && m.fc === c);
  } else {
    selected = null;
    validMoves = [];
  }
  renderBoard();
}

function renderBoard() {
  boardEl.innerHTML = "";
  for (let r = 0; r < 8; r++) {
    for (let c = 0; c < 8; c++) {
      const cell = document.createElement("div");
      cell.className = "sq " + ((r + c) % 2 === 0 ? "light" : "dark");
      if (selected && selected.r === r && selected.c === c) cell.classList.add("selected");
if (lastMove && ((lastMove.fr === r && lastMove.fc === c) || (lastMove.tr === r && lastMove.tc === c))) cell.classList.add("last-move");
if (validMoves.some(m => m.tr === r && m.tc === c)) cell.classList.add("hint");
const p = board[r][c];
if (p) {
const span = document.createElement("span");
span.className = isWhite(p) ? "w-piece" : "b-piece";
span.innerText = glyphs[p];
cell.appendChild(span);
}
cell.onclick = () => onCellClick(r, c);
boardEl.appendChild(cell);
}
}
}
function resetGame() {
initBoard();
turn = "w";
selected = null;
validMoves = [];
lastMove = null;
gameOver = false;
aiThinking = false;
checkGameState();
renderBoard();
}
resetGame();


"""
components.html(game_html, height=620)
