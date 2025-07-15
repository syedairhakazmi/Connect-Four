# 🎮 Connect Four – Python Game with AI (Minimax + Alpha-Beta Pruning)

This is a **command-line implementation of the classic Connect Four game** built in Python. The game features a human vs. AI gameplay mode, where the AI uses the **Minimax algorithm** with **Alpha-Beta pruning** to make smart decisions.

---

## 🧠 Features

- 2-player turn-based gameplay (Human vs AI)
- Game board printed after every move
- Full win/draw detection
- AI powered by Minimax with Alpha-Beta Pruning
- Configurable search depth (default: 6)
- No external libraries required

---

## 📌 Game Rules

- The game is played on a **6-row × 7-column grid**.
- Players take turns dropping discs into columns (1–7).
- The disc drops to the lowest available cell in the selected column.
- The first player to connect four of their discs (horizontally, vertically, or diagonally) wins.
- If the board is full and no player has won, the game ends in a draw.

---

## 🧠 AI Logic

- The AI evaluates possible moves up to a specified depth (default: 6).
- Alpha-Beta pruning is used to improve the efficiency of the Minimax algorithm.
- A scoring function is used to prioritize the center column and evaluate winning opportunities.

---

## 💻 How to Run

Make sure you have Python 3.x installed.

```bash
python connect_four.py
```

## 🕹️ Controls
- Enter a column number between 1 and 7 when prompted (Human move).

- The AI will respond automatically after your move.

- The board updates after every move.

## 📂 File Structure
```bash
connect_four.py  # Main script containing game logic and AI
README.md        # This file
```

## 🛠️ Technologies Used
-- Python 3.x

-- Minimax Algorithm

-- Alpha-Beta Pruning

-- 2D Lists for board representation

-- Text-based UI (no external libraries)

## 🏁 End Conditions
-- ✅ If a player connects four discs in any direction, they win.

-- ❌ If no valid moves are left, it's a draw.

-- 🎉 Game ends with a message announcing the winner or a draw.

## 📃 License
This project is open-source and available under the MIT License.

## 🙋‍♀️ Author
-- Syeda Irha Azhar Kazmi
-- BS Artificial Intelligence, FAST NUCES Islamabad
-- LinkedIn · GitHub
