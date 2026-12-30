# 🎮 Connect Four - Python Game with AI (Minimax + Alpha-Beta Pruning)

A colourful, kid-friendly take on the classic **Connect Four**, built with **Python and Pygame**. Play against a friend, or against an AI that uses the **Minimax algorithm** with **Alpha-Beta pruning**.

---

## ✨ Features

- **Two game modes:** Human vs Computer, or two players with custom names
- **Three difficulty levels:** Easy, Medium and Hard
- **Multiple screens:** main menu, match setup, how to play, game board, pause, winner popup and leaderboard
- **Playful visuals:** smiley discs, falling animations, floating balloons, confetti and funny comments
- **Sound:** background music and effects generated in code, so no audio files are needed
- **Helpers:** hints and undo
- **Saved results:** wins, losses and draws are kept in a leaderboard
- **Full screen** by default, with a windowed option

---

## 📌 Game Rules

- The game is played on a **6-row × 7-column grid**.
- Players take turns dropping discs into columns 1–7.
- A disc falls to the lowest empty cell in its column.
- The first player to connect four discs horizontally, vertically or diagonally wins.
- If the board fills up with no winner, the round is a draw.

---

## 🧠 AI Logic

| Level | Search depth | Behaviour |
|---|---|---|
| Easy | 2 | Makes a random move about 35% of the time |
| Medium | 4 | Favours the centre column |
| Hard | 6 | Also scores open twos and threes, and penalises the opponent's open threes |

- **Alpha-Beta pruning** skips branches that cannot change the result.
- **Centre-first move ordering** helps it prune more.
- **Depth-aware scoring** makes the AI prefer faster wins and delay losses.
- The AI thinks in a **background thread**, so animations keep running.

---

## 💻 How to Run

You need Python 3 and Pygame.

```bash
pip install pygame
python connect_four.py
```

---

## 🕹️ Controls

| Input | Action |
|---|---|
| Mouse click or keys 1–7 | Drop a disc |
| H | Show a hint |
| U | Undo a move |
| Esc | Pause or go back |
| M | Mute or unmute |
| F11 | Switch full screen on or off |

---

## 📂 File Structure

```bash
connect_four.py       # Game logic, AI and interface
connect4_stats.json   # Leaderboard data (created after your first match)
README.md             # This file
```

---

## 🛠️ Technologies Used

- Python 3
- Pygame
- Minimax with Alpha-Beta pruning
- 2D lists for board representation
- JSON for saving results

---

## 📃 License

This project is open-source and available under the MIT License.

## 🙋‍♀️ Author

- Syeda Irha Azhar Kazmi
- LinkedIn · GitHub
