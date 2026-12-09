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
  .controls { display: flex; gap: 8px; margin-bottom: 10px; justify-content: center; }
  select, button { padding: 8px 12px; font-size: 14px; font-weight: bold; border-radius: 6px; border: none; cursor: pointer; }
  select { background: #2c2c35; color: #fff; border: 1px solid #555; }
  button { background: #4caf50; color: #fff; }
  #status { margin-bottom: 10px; font-size: 15px; font-weight: bold; color: #ffeb3b; text-align: center; }
  #board { display: grid; grid-template-columns: repeat(8, 1fr); width: 100%; max-width: 360px; aspect-ratio: 1 / 1; border: 4px solid #4a3525; }
  .sq { display: flex; justify-content: center; align-items: center; font-size: min(9.5vw, 38px); cursor: pointer; position: relative; }
  .light { background: #f0d9b5; }
  .dark { background: #b58863; }
  .selected { background: #7fc97f !important; }
  .last { background: rgba(255, 255, 50, 0.45) !important; }
  .hint::after { content: ""; width: 28%; height: 28%; background: rgba(0,0,0,0.3); border-radius: 50%; position: absolute; }
  .w { color: #fff; text-shadow: 0 2px 3px #000, 0 0 2px #000; }
  .b { color: #111; }
</style>
</head>
<body>
<div class="controls">
  <select id="diff" onchange="resetGame()">
    <option value="1">Mode: Easy</option>
    <option value="2" selected>Mode: Medium</option>
    <option value="3">Mode: Hard</option>
  </select>
  <button onclick="resetGame()">Main Ulang</button>
</div>
<div id="status">Giliran Anda (Putih)</div>
<div id="board"></div>

<script>
const boardEl = document.getElementById("board"), statusEl = document.getElementById("status");
const glyphs = { p:"♟", r:"♜", n:"♞", b:"♝", q:"♛", k:"♚", P:"♙", R:"♖", N:"♘", B:"♗", Q:"♕", K:"♔" };
const vals = { p:100, n:320, b:330, r:500, q:900, k:20000 };
let board = [], turn = "w", sel = null, moves = [], last = null, over = false, busy = false;

const isW = p => p && p === p.toUpperCase();
const colOf = p => !p ? null : (isW(p) ? "w" : "b");
const inB = (r, c) => r >= 0 && r < 8 && c >= 0 && c < 8;

function pseudo(b, r, c) {
  const p = b[r][c]; if (!p) return [];
  const col = colOf(p), t = p.toLowerCase(), res = [];
  const slide = dirs => {
    for (let [dr, dc] of dirs) {
      let nr = r + dr, nc = c + dc;
      while (inB(nr, nc)) {
        if (!b[nr][nc]) res.push({fr:r, fc:c, tr:nr, tc:nc});
        else { if (colOf(b[nr][nc]) !== col) res.push({fr:r, fc:c, tr:nr, tc:nc}); break; }
        nr += dr; nc += dc;
      }
    }
  };
  if (t === "p") {
    const d = col === "w" ? -1 : 1, sr = col === "w" ? 6 : 1;
    if (inB(r+d, c) && !b[r+d][c]) {
      res.push({fr:r, fc:c, tr:r+d, tc:c});
      if (r === sr && !b[r+d*2][c]) res.push({fr:r, fc:c, tr:r+d*2, tc:c});
    }
    for (let dc of [-1, 1]) if (inB(r+d, c+dc) && b[r+d][c+dc] && colOf(b[r+d][c+dc]) !== col) res.push({fr:r, fc:c, tr:r+d, tc:c+dc});
  } else if (t === "n") {
    for (let [dr, dc] of [[-2,-1],[-2,1],[-1,-2],[-1,2],[1,-2],[1,2],[2,-1],[2,1]]) if (inB(r+dr, c+dc) && colOf(b[r+dr][c+dc]) !== col) res.push({fr:r, fc:c, tr:r+dr, tc:c+dc});
  } else if (t === "b") slide([[-1,-1],[-1,1],[1,-1],[1,1]]);
  else if (t === "r") slide([[-1,0],[1,0],[0,-1],[0,1]]);
  else if (t === "q") slide([[-1,-1],[-1,1],[1,-1],[1,1],[-1,0],[1,0],[0,-1],[0,1]]);
  else if (t === "k") {
    for (let dr=-1; dr<=1; dr++) for (let dc=-1; dc<=1; dc++) if ((dr||dc) && inB(r+dr, c+dc) && colOf(b[r+dr][c+dc]) !== col) res.push({fr:r, fc:c, tr:r+dr, tc:c+dc});
  }
  return res;
}

function doMove(b, m) {
  const nb = b.map(row => row.slice());
  let p = nb[m.fr][m.fc];
  if (p === "P" && m.tr === 0) p = "Q";
  if (p === "p" && m.tr === 7) p = "q";
  nb[m.tr][m.tc] = p; nb[m.fr][m.fc] = "";
  return nb;
}

function inCheck(b, col) {
  const k = col === "w" ? "K" : "k", opp = col === "w" ? "b" : "w";
  let kr = -1, kc = -1;
  for (let r=0; r<8; r++) for (let c=0; c<8; c++) if (b[r][c] === k) { kr = r; kc = c; }
  if (kr === -1) return true;
  for (let r=0; r<8; r++) for (let c=0; c<8; c++) if (colOf(b[r][c]) === opp && pseudo(b, r, c).some(m => m.tr === kr && m.tc === kc)) return true;
  return false;
}

function legal(b, col) {
  let res = [];
  for (let r=0; r<8; r++) for (let c=0; c<8; c++) if (colOf(b[r][c]) === col) for (let m of pseudo(b, r, c)) if (!inCheck(doMove(b, m), col)) res.push(m);
  return res;
}

function evalB(b) {
  let s = 0;
  for (let r=0; r<8; r++) for (let c=0; c<8; c++) {
    const p = b[r][c]; if (!p) continue;
    let v = vals[p.toLowerCase()] + (p.toLowerCase() === "p" ? (isW(p) ? (6-r)*10 : (r-1)*10) : 0);
    s += isW(p) ? v : -v;
  }
  return s;
}

function minimax(b, d, a, bt, max) {
  const col = max ? "w" : "b", mvs = legal(b, col);
  if (d === 0 || !mvs.length) return !mvs.length ? (inCheck(b, col) ? (max ? -90000-d : 90000+d) : 0) : evalB(b);
  let best = max ? -999999 : 999999;
  for (let m of mvs) {
    const v = minimax(doMove(b, m), d-1, a, bt, !max);
    if (max) { best = Math.max(best, v); a = Math.max(a, best); }
    else { best = Math.min(best, v); bt = Math.min(bt, best); }
    if (bt <= a) break;
  }
  return best;
}

function aiTurn() {
  const mvs = legal(board, "b"); if (!mvs.length) return checkState();
  const mode = document.getElementById("diff").value;
  let chosen = mvs[Math.floor(Math.random() * mvs.length)];
  if (mode !== "1") {
    let bestV = 999999;
    mvs.sort(() => Math.random() - 0.5);
    for (let m of mvs) {
      const v = minimax(doMove(board, m), parseInt(mode) - 1, -1000000, 1000000, true);
      if (v < bestV) { bestV = v; chosen = m; }
    }
  }
  board = doMove(board, chosen); last = chosen; turn = "w"; busy = false;
  checkState(); draw();
}

function checkState() {
  const mvs = legal(board, turn), chk = inCheck(board, turn);
  if (!mvs.length) { over = true; statusEl.innerText = chk ? (turn === "w" ? "SKAKMAT! Anda Kalah" : "SKAKMAT! Anda Menang!") : "Seri (Stalemate)!"; }
  else statusEl.innerText = busy ? "Komputer berpikir..." : ((chk ? "SKAK! " : "") + "Giliran Anda (Putih)");
}

function clickSq(r, c) {
  if (over || busy || turn !== "w") return;
  const mv = moves.find(m => m.tr === r && m.tc === c);
  if (mv) {
    board = doMove(board, mv); last = mv; sel = null; moves = []; turn = "b"; busy = true;
    checkState(); draw(); setTimeout(aiTurn, 120); return;
  }
  if (isW(board[r][c])) { sel = {r, c}; moves = legal(board, "w").filter(m => m.fr === r && m.fc === c); }
  else { sel = null; moves = []; }
  draw();
}

function draw() {
  boardEl.innerHTML = "";
  for (let r=0; r<8; r++) for (let c=0; c<8; c++) {
    const d = document.createElement("div");
    d.className = "sq " + ((r+c)%2 === 0 ? "light" : "dark");
    if (sel && sel.r === r && sel.c === c) d.classList.add("selected");
    if (last && ((last.fr===r && last.fc===c) || (last.tr===r && last.tc===c))) d.classList.add("last");
    if (moves.some(m => m.tr === r && m.tc === c)) d.classList.add("hint");
    const p = board[r][c];
    if (p) { const s = document.createElement("span"); s.className = isW(p) ? "w" : "b"; s.innerText = glyphs[p]; d.appendChild(s); }
    d.onclick = () => clickSq(r, c);
    boardEl.appendChild(d);
  }
}

function resetGame() {
  board = [
    ["r","n","b","q","k","b","n","r"],
    ["p","p","p","p","p","p","p","p"],
    ["","","","","","","",""],["","","","","","","",""],["","","","","","","",""],["","","","","","","",""],
    ["P","P","P","P","P","P","P","P"],
    ["R","N","B","Q","K","B","N","R"]
  ];
  turn = "w"; sel = null; moves = []; last = null; over = false; busy = false;
  checkState(); draw();
}

resetGame();
</script>
</body>
</html>"""

components.html(game_html, height=620)