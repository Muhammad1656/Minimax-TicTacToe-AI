# ✕ ◯ PyTacToe — An Unbeatable Tic-Tac-Toe Engine

> A pure-Python Tic-Tac-Toe game with a mathematically unbeatable AI opponent — powered by the Minimax algorithm with alpha-beta pruning. No external game logic libraries. Just clean architecture and exhaustively verified correctness.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow)
![Status](https://img.shields.io/badge/AI-Exhaustively%20Verified%20Unbeatable-success)
![Architecture](https://img.shields.io/badge/Architecture-MVC-orange)

---

## 📖 Overview

**PyTacToe** is a complete Tic-Tac-Toe implementation built around one core engineering promise: the AI opponent is not just "good" — it is **provably, mathematically unbeatable**.

Most "unbeatable" Tic-Tac-Toe AIs are claimed but never actually proven. This project doesn't just implement Minimax — it ships with a test suite that **exhaustively enumerates every possible opponent strategy** against the AI (every single line a human could ever play, not a sample of them) and confirms zero losses across all of them, for both the first-player (X) and second-player (O) cases.

The game logic (`TicTacToeEngine.py`) and the terminal interface (`TicTacToeMain.py`) are strictly separated under an MVC architecture, so the rules engine has zero knowledge of how moves are displayed or collected — and could be reused behind a completely different frontend without modification.

---

## ✨ Features

### 🧠 Minimax AI — Exhaustively Verified Unbeatable
- **Full game-tree search.** The AI recursively explores every possible continuation of the game from the current position, assuming the opponent always plays their best possible counter-move.
- **Alpha-beta pruning** cuts off branches that can't possibly affect the final decision, keeping every AI move computation fast (Tic-Tac-Toe's small search space means this is near-instant, but the pruning is implemented correctly and scales the same technique used in real game engines).
- **Depth-aware scoring.** Among multiple winning lines, the AI prefers the *fastest* win; among multiple losing lines (which should never actually occur against it), it would prefer the *slowest* loss — this produces decisive, natural-looking play rather than arbitrary "technically optimal" stalling.
- **Proven, not just claimed.** The included test suite enumerates the AI's behavior against **every possible opponent move sequence** (73 full games when the AI plays second, 569 full games when the AI plays first) and confirms zero losses in any of them, plus head-to-head verification against a second perfect Minimax player.

### 🏗️ Strict MVC Architecture
- **`TicTacToeEngine.py` (Model)** — owns the board, turn order, move validation, win/draw detection, and the AI. Contains zero rendering or input-handling code.
- **`TicTacToeMain.py` (View/Controller)** — owns the terminal UI, menus, and input parsing. Contains zero game-rule logic; it only ever calls into the engine and trusts its validation.
- This separation means the engine could power a `pygame` GUI, a web frontend, or a Discord bot tomorrow with no changes to a single rule.

### ✅ Strict Rule Enforcement
- Perfect 3×3 grid representation with full bounds checking.
- **X always moves first**, with strict turn alternation enforced by the engine (not assumed by the UI).
- A move on an already-occupied square — or any out-of-bounds coordinate — is rejected with a dedicated `InvalidMoveError`, never silently ignored or corrected.
- All **8 winning lines** (3 rows, 3 columns, 2 diagonals) are checked on every move, with the exact winning line returned for UI highlighting.
- **Draw detection** correctly triggers only when the board is completely full *and* no winning line exists — never mistaken for an early stalemate.

### 🎨 Polished Terminal Experience
- Colorized board rendering (X and O in distinct colors) with clean coordinate labels.
- The winning line is visually bracketed in the final board display.
- Two game modes: **Player vs Player** and **Player vs AI**, with the option to play as X (first) or O (second) against the AI.
- Friendly, validated input prompts — typos, out-of-range coordinates, and occupied-cell attempts all produce clear, specific error messages instead of crashing.
- Quit anytime with `q`, and replay instantly with a `y/n` prompt at game end.

---

## 📁 Folder Structure

```
PyTacToe/
│
├── TicTacToeEngine.py   # MODEL — Board state, rules, win/draw detection, Minimax AI
├── TicTacToeMain.py      # VIEW/CONTROLLER — Terminal UI, menus, input handling
├── test_engine.py        # Exhaustive correctness + "AI never loses" verification suite
└── README.md             # You are here
```

| File | Responsibility |
|---|---|
| `TicTacToeEngine.py` | `GameState` (board, turns, win/draw logic) and `MinimaxAI` (the unbeatable opponent). No `print()`, no `input()`, no UI concerns at all. |
| `TicTacToeMain.py` | `TicTacToeCLI` — menus, board rendering, input parsing, and orchestrating turns between humans and/or the AI. No win-checking or move-legality logic of its own; it defers entirely to the engine. |

---

## 🚀 Installation & Running

### Prerequisites
- Python 3.9 or higher
- No external packages required — **pure standard library only**.

### 1. Clone or download the project
```bash
git clone https://github.com/Muhammad1656/Minimax-TicTacToe-AI.git
cd Minimax-TicTacToe-AI
```

### 2. Run the game
```bash
python TicTacToeMain.py
```
That's it — there's nothing to install. The entire game runs on the Python standard library.

### 3. (Optional) Verify the AI is genuinely unbeatable
Run the included test suite to independently confirm correctness on your machine:
```bash
python test_engine.py
```
You should see `ALL TESTS PASSED`, including exhaustive confirmation that the AI never loses across every possible opponent line, in both the X and O seats.

### How to Play
1. Choose **Player vs Player** or **Player vs AI** from the main menu.
2. If playing the AI, choose whether you want to move first (as X) or second (as O).
3. Enter moves as `row col` using the on-screen 1–3 coordinate labels (e.g. `2 3` for the middle row, right column).
4. Type `q` at any move prompt to quit immediately.
5. After the game ends, choose whether to play again.

---

## 🧩 Design Notes

- **Why exhaustive verification instead of a few sample games?** A handful of test games can hide bugs that only manifest against specific, less-common opponent strategies. Tic-Tac-Toe's game tree is small enough to fully enumerate, so this project does exactly that — it's the difference between "we tried it a bunch and it worked" and "we proved it cannot lose."
- **Why does `make_move` raise an exception on illegal moves instead of just returning `False`?** Silent failures (ignored invalid moves) are a common source of confusing bugs in turn-based game UIs. An explicit `InvalidMoveError` forces every caller — including future frontends built on this engine — to consciously handle the invalid case rather than accidentally proceed as if a move succeeded.
- **Why depth-aware scoring in Minimax?** A plain Minimax implementation is correct but can produce oddly passive play — happy to win in 9 moves when it could win in 3, since both outcomes score identically as "a win." Subtracting search depth from the win score (and adding it to the loss score) makes the AI prefer quick, decisive wins and resist losses for as long as mathematically possible, without changing the optimality guarantee at all.

---

## 📜 License

This project is released under the MIT License. Use it, fork it, learn from it, or build your own engine on top of it.

---

<p align="center"><i>Built with strict MVC separation and an AI whose "unbeatable" claim is backed by exhaustive proof, not just confidence.</i></p>
