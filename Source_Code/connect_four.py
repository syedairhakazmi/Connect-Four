"""Connect Four: pygame edition.  Run: pip install pygame  then  python connect_four.py"""
import json, math, random, sys, threading
from array import array
import pygame

# ================== Game Constants ==================
rows, cols = 6, 7
human, AI, empty_cell = 'X', 'O', '.'
LEVELS = {"Easy": (2, False), "Medium": (4, False), "Hard": (6, True)}

# ================== Board + AI (your logic) ==================
def create_board():
    return [[empty_cell] * cols for _ in range(rows)]

def is_valid(board, col):
    return board[0][col] == empty_cell

def get_next_row(board, col):
    for r in reversed(range(rows)):
        if board[r][col] == empty_cell:
            return r
    return None

def get_valid_locations(board):
    return [c for c in range(cols) if is_valid(board, c)]

def all_lines():
    for r in range(rows):
        for c in range(cols):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (-1, 1)):
                if 0 <= r + 3 * dr < rows and 0 <= c + 3 * dc < cols:
                    yield [(r + i * dr, c + i * dc) for i in range(4)]

LINES = list(all_lines())

def winning_cells(board, piece):
    for line in LINES:
        if all(board[r][c] == piece for r, c in line):
            return line
    return None

def score_position(board, piece, smart):
    score = 3 * sum(board[r][cols // 2] == piece for r in range(rows))
    if smart:  # Hard mode also values open twos and threes
        for line in LINES:
            cells = [board[r][c] for r, c in line]
            mine, free = cells.count(piece), cells.count(empty_cell)
            if free and mine + free == 4:
                score += {3: 8, 2: 3}.get(mine, 0)
            elif free == 1 and mine == 0:
                score -= 7
    return score

def minimax(board, depth, alpha, beta, maximizing, smart):
    if winning_cells(board, AI):
        return None, 1000000 + depth      # prefer faster wins
    if winning_cells(board, human):
        return None, -1000000 - depth     # delay losses
    valid = get_valid_locations(board)
    if not valid:
        return None, 0
    if depth == 0:
        return None, score_position(board, AI, smart)
    valid.sort(key=lambda c: abs(c - 3))  # centre first prunes more
    best_col, value = valid[0], -math.inf if maximizing else math.inf
    for col in valid:
        row = get_next_row(board, col)
        board[row][col] = AI if maximizing else human
        score = minimax(board, depth - 1, alpha, beta, not maximizing, smart)[1]
        board[row][col] = empty_cell
        if (score > value) if maximizing else (score < value):
            best_col, value = col, score
        if maximizing:
            alpha = max(alpha, value)
        else:
            beta = min(beta, value)
        if alpha >= beta:
            break
    return best_col, value

def best_move(board, piece, depth, smart):
    view = [[empty_cell if x == empty_cell else AI if x == piece else human for x in row] for row in board]
    return minimax(view, depth, -math.inf, math.inf, True, smart)[0]

# ================== Look ==================
W, H, CELL, BX, BY = 900, 720, 76, 184, 166
BG, PANEL, BOARD = (150, 220, 255), (255, 255, 255), (86, 76, 214)
SKY, PURPLE, GREEN = (255, 92, 138), (255, 200, 30), (60, 205, 120)  # player 1, player 2, highlight
TEXT, MUTED = (40, 28, 90), (86, 70, 140)
CANDY = [SKY, PURPLE, GREEN, (255, 140, 50), (180, 120, 255), (40, 200, 220)]
COLORS = {human: SKY, AI: PURPLE}
QUIPS = ["Boing!", "Sneaky move!", "Ooh, spicy!", "My grandma saw that coming.", "Plop! Nailed it.",
         "Big brain time!", "Wheeee!", "Was that on purpose?", "The disc is very happy."]
JOKES = ["The loser owes everyone a silly dance.", "Victory wiggle time!",
         "Somebody call the trophy shop!", "That was egg-cellent."]

def make_sound(notes, volume=0.3):
    """Build a sound from (start_hz, end_hz, milliseconds) notes, so no audio files are needed."""
    rate, _, channels = pygame.mixer.get_init()
    data = array("h")
    for start, end, ms in notes:
        n, phase = int(rate * ms / 1000), 0.0
        for i in range(n):
            phase += 2 * math.pi * (start + (end - start) * i / n) / rate
            fade = min(1, i / 200) * (1 - i / n)
            data.extend([int(32767 * volume * fade * math.sin(phase))] * channels)
    return pygame.mixer.Sound(buffer=data.tobytes())

STATS_FILE = "connect4_stats.json"

class Game:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 1, 512)
        pygame.init()
        pygame.display.set_caption("Connect Four")
        dw, dh = pygame.display.get_desktop_sizes()[0]
        self.full_w = max(W, round(H * dw / dh))
        self.ox = (self.full_w - W) // 2
        self.full = pygame.display.set_mode((self.full_w, H), pygame.SCALED | pygame.RESIZABLE | pygame.FULLSCREEN)
        self.win = self.full.subsurface((self.ox, 0, W, H))
        self.clock = pygame.time.Clock()
        self.muted, self.quip, self.sounds = False, "", {}
        if pygame.mixer.get_init():
            tunes = {"pop": [(500, 900, 70)], "drop": [(900, 300, 250)], "boing": [(180, 420, 90), (420, 200, 120)],
                     "oops": [(250, 120, 300)], "hint": [(880, 880, 90), (1320, 1320, 150)],
                     "win": [(f, f, 130) for f in (523, 659, 784, 1047, 784)] + [(1047, 1047, 400)]}
            self.sounds = {name: make_sound(notes) for name, notes in tunes.items()}
            melody = (523, 659, 784, 659, 587, 698, 880, 698, 523, 659, 784, 1047, 880, 784, 659, 587)
            self.music = make_sound([(f, f, 280) for f in melody], 0.07)
            self.music.play(loops=-1)
        self.fonts = {}
        self.screen, self.mode, self.level = "menu", "ai", "Medium"
        self.names, self.field = ["Player 1", "Player 2"], None
        self.buttons, self.confetti, self.gen = [], [], 0
        try:
            with open(STATS_FILE) as f:
                self.stats = json.load(f)
        except (OSError, ValueError):
            self.stats = {}

    def play(self, name):
        if not self.muted and name in self.sounds:
            self.sounds[name].play()

    def toggle_mute(self):
        self.muted = not self.muted
        if self.sounds:
            self.music.stop() if self.muted else self.music.play(loops=-1)

    # ---------- drawing helpers ----------
    def mouse(self):
        x, y = pygame.mouse.get_pos()
        return x - self.ox, y

    def text(self, msg, size, pos, color=TEXT, bold=False):
        key = (size, bold)
        if key not in self.fonts:
            name = "comicsansms,chalkboardse,comicneue,segoeui,arial"
            self.fonts[key] = pygame.font.SysFont(name, size, bold)
        img = self.fonts[key].render(msg, True, color)
        self.win.blit(img, img.get_rect(center=pos))

    def button(self, label, x, y, w, action, on=False, color=None):
        color = color or CANDY[(x + y) // 70 % len(CANDY)]
        rect = pygame.Rect(0, 0, w, 52)
        rect.center = (x, y)
        hover = rect.collidepoint(self.mouse())
        pygame.draw.rect(self.win, TEXT, rect.move(0, 5), border_radius=22)
        rect.y -= 3 if hover else 0
        pygame.draw.rect(self.win, color if on or hover else PANEL, rect, border_radius=22)
        pygame.draw.rect(self.win, color, rect, 4, border_radius=22)
        self.text(label, 22, rect.center, TEXT, True)
        self.buttons.append((rect, lambda: (self.play("pop"), action())))

    def go(self, screen):
        self.screen, self.field = screen, None

    def set(self, attr, value):
        setattr(self, attr, value)

    # ---------- match control ----------
    def start_match(self):
        self.players = [self.names[0].strip() or "Player 1",
                        "Computer" if self.mode == "ai" else self.names[1].strip() or "Player 2"]
        self.score, self.starter = [0, 0], 0
        self.new_round()

    def new_round(self):
        self.gen += 1  # discards any AI answer from an old round
        self.board, self.history, self.confetti = create_board(), [], []
        self.turn = human if self.starter == 0 else AI
        self.anim = self.line = self.result = self.hint = self.ai_answer = None
        self.thinking, self.quip = False, "Let the silliness begin!"
        self.go("game")

    def name_of(self, piece):
        return self.players[0 if piece == human else 1]

    def ai_turn(self):
        return self.mode == "ai" and self.turn == AI

    def drop(self, col):
        if self.anim or self.result:
            return
        if not is_valid(self.board, col):
            self.play("oops")
            self.quip = "That column is stuffed! Try another."
            return
        self.play("drop")
        self.anim = [col, get_next_row(self.board, col), self.turn, BY - 50, 0]
        self.hint = None

    def human_drop(self, col):
        if not self.ai_turn():
            self.drop(col)

    def land(self):
        col, row, piece = self.anim[:3]
        self.anim = None
        self.board[row][col] = piece
        self.play("boing")
        self.quip = random.choice(QUIPS)
        self.history.append((row, col, piece))
        self.line = winning_cells(self.board, piece)
        if self.line:
            self.finish(piece)
        elif not get_valid_locations(self.board):
            self.finish(None)
        else:
            self.turn = AI if piece == human else human

    def finish(self, winner):
        self.result = winner or "draw"
        self.joke = random.choice(JOKES) if winner else "Everybody gets a pretend cookie."
        self.play("win" if winner else "oops")
        if winner:
            self.score[0 if winner == human else 1] += 1
            self.confetti = [[random.randrange(self.full_w), random.randrange(-H, 0), random.uniform(2, 6),
                              random.choice(CANDY)] for _ in range(140)]
        for piece in (human, AI):
            record = self.stats.setdefault(self.name_of(piece), [0, 0, 0])  # W, L, D
            record[2 if not winner else 0 if winner == piece else 1] += 1
        try:
            with open(STATS_FILE, "w") as f:
                json.dump(self.stats, f)
        except OSError:
            pass

    def rematch(self):
        self.starter ^= 1
        self.new_round()

    def undo(self):
        if self.anim or self.result or self.thinking:
            return
        wanted = [m for m in self.history if self.mode == "2p" or m[2] == human]
        if not wanted:
            return
        while True:
            row, col, piece = self.history.pop()
            self.board[row][col], self.turn, self.hint = empty_cell, piece, None
            if self.mode == "2p" or piece == human:
                break

    def show_hint(self):
        if not (self.anim or self.result or self.ai_turn()):
            self.hint = best_move(self.board, self.turn, 4, True)
            self.play("hint")

    def think(self):
        self.thinking = True
        gen, board = self.gen, [r[:] for r in self.board]
        depth, smart = LEVELS[self.level]
        mistake = self.level == "Easy" and random.random() < 0.35

        def work():
            col = random.choice(get_valid_locations(board)) if mistake else best_move(board, AI, depth, smart)
            pygame.time.wait(450)
            self.ai_answer = (gen, col)
        threading.Thread(target=work, daemon=True).start()

    # ---------- screens ----------
    def draw_menu(self):
        t = pygame.time.get_ticks() / 400
        for i, color in enumerate((SKY, PURPLE, GREEN, SKY)):
            self.disc(330 + i * 80, 110 + int(8 * math.sin(t + i)), color, 30)
        for i, letter in enumerate("Connect Four"):
            y = 215 + int(7 * math.sin(t * 1.5 + i * 0.6))
            self.text(letter, 76, (175 + i * 50 + 3, y + 4), TEXT, True)
            self.text(letter, 76, (175 + i * 50, y), PANEL if i % 2 else SKY, True)
        self.text("Line up four before your rival does", 24, (450, 275), MUTED)
        items = [("Play", lambda: self.go("setup")), ("How to play", lambda: self.go("help")),
                 ("Leaderboard", lambda: self.go("board")), ("Quit", sys.exit)]
        for i, (label, action) in enumerate(items):
            self.button(label, 450, 360 + i * 70, 280, action, on=i == 0)

        self.button("Full screen", 330, 660, 200, pygame.display.toggle_fullscreen)
        self.button("Sound off" if self.muted else "Sound on", 570, 660, 200, self.toggle_mute)

    def draw_setup(self):
        self.text("Set up your match", 48, (450, 80), bold=True)
        self.button("Vs computer", 320, 170, 240, lambda: self.set("mode", "ai"), self.mode == "ai")
        self.button("Two players", 580, 170, 240, lambda: self.set("mode", "2p"), self.mode == "2p")
        for i in range(1 if self.mode == "ai" else 2):
            y = 260 + i * 70
            label = self.names[i] + ("|" if self.field == i else "")
            self.button(label, 450, y, 500, lambda i=i: self.set("field", i), color=(SKY, PURPLE)[i])
        self.text("Click a name to edit it", 18, (450, 370), MUTED)
        if self.mode == "ai":
            for i, level in enumerate(LEVELS):
                self.button(level, 290 + i * 160, 440, 140, lambda v=level: self.set("level", v),
                            self.level == level, GREEN)
        self.button("Start match", 450, 560, 280, self.start_match, True)
        self.button("Back", 450, 630, 180, lambda: self.go("menu"))

    def draw_help(self):
        self.text("How to play", 48, (450, 90), bold=True)
        lines = ["Take turns dropping a disc into one of seven columns.",
                 "Four in a row wins: across, down or diagonal.",
                 "Click a column or press keys 1 to 7.",
                 "H hint, U undo, Esc pause, F11 full screen, M mute.",
                 "Tip: the centre column joins the most winning lines."]
        for i, line in enumerate(lines):
            self.text(line, 24, (450, 200 + i * 60))
        self.button("Back", 450, 580, 200, lambda: self.go("menu"))

    def draw_board(self):
        self.text("Leaderboard", 48, (450, 80), bold=True)
        ranked = sorted(self.stats.items(), key=lambda kv: (-kv[1][0], kv[1][1]))[:8]
        if not ranked:
            self.text("No matches yet. Play one to get on the board.", 24, (450, 300), MUTED)
        else:
            for x, head in zip((270, 500, 590, 680), ("Player", "Won", "Lost", "Drawn")):
                self.text(head, 20, (x, 160), MUTED)
            for i, (name, rec) in enumerate(ranked):
                for x, value in zip((270, 500, 590, 680), (name, *rec)):
                    self.text(str(value), 26, (x, 210 + i * 45), GREEN if i == 0 else TEXT)
        self.button("Back", 450, 630, 200, lambda: self.go("menu"))

    def disc(self, x, y, color, radius=33, mood="happy"):
        pygame.draw.circle(self.win, color, (x, y), radius)
        pygame.draw.circle(self.win, TEXT, (x, y), radius, 3)
        k = radius / 33
        blink = (pygame.time.get_ticks() + x * 7 + y * 13) % 3500 < 130
        for side in (-1, 1):
            eye = (int(x + side * 11 * k), int(y - 8 * k))
            if blink:
                pygame.draw.line(self.win, TEXT, (eye[0] - 5, eye[1]), (eye[0] + 5, eye[1]), 3)
            else:
                pygame.draw.circle(self.win, PANEL, eye, int(7 * k))
                pygame.draw.circle(self.win, TEXT, eye, int(4 * k))
        if mood == "wow":
            pygame.draw.circle(self.win, TEXT, (x, int(y + 11 * k)), int(7 * k))
        else:
            mouth = pygame.Rect(0, 0, int(30 * k), int(24 * k))
            mouth.center = (x, int(y + 5 * k))
            pygame.draw.arc(self.win, TEXT, mouth, math.pi * 1.1, math.pi * 1.9, 4)

    def draw_game(self):
        for i, (piece, x) in enumerate(((human, 160), (AI, 740))):
            card = pygame.Rect(x - 130, 18, 260, 82)
            pygame.draw.rect(self.win, COLORS[piece], card, border_radius=24)
            if self.turn == piece and not self.result:
                pygame.draw.rect(self.win, TEXT, card, 5, border_radius=24)
            self.text(self.players[i], 24, (x, 45), TEXT, True)
            self.text(f"{self.score[i]} wins", 20, (x, 78), MUTED)
        status = "Computer is thinking" + "." * (pygame.time.get_ticks() // 300 % 4) if self.thinking \
            else f"{self.name_of(self.turn)}'s turn"
        self.text("" if self.result else status, 22, (450, 45), TEXT, True)
        self.text("" if self.result else self.quip, 18, (450, 85), MUTED)

        pygame.draw.rect(self.win, BOARD, (BX - 12, BY - 12, cols * CELL + 24, rows * CELL + 24), border_radius=22)
        for r in range(rows):
            for c in range(cols):
                x, y = BX + c * CELL + CELL // 2, BY + r * CELL + CELL // 2
                if self.board[r][c] == empty_cell:
                    pygame.draw.circle(self.win, BG, (x, y), 33)
                else:
                    self.disc(x, y, COLORS[self.board[r][c]])
        if self.line:
            for r, c in self.line:
                glow = 36 + int(3 * math.sin(pygame.time.get_ticks() / 120))
                pygame.draw.circle(self.win, GREEN, (BX + c * CELL + CELL // 2, BY + r * CELL + CELL // 2), glow, 5)

        mx, my = self.mouse()
        col = (mx - BX) // CELL
        if self.anim:
            self.disc(BX + self.anim[0] * CELL + CELL // 2, int(self.anim[3]), COLORS[self.anim[2]], mood="wow")
        elif not self.result and not self.ai_turn() and 0 <= col < cols and BY - 70 < my < BY + rows * CELL:
            self.disc(BX + col * CELL + CELL // 2, BY - 40, COLORS[self.turn], 26)
        if self.hint is not None:
            self.text("Try here", 18, (BX + self.hint * CELL + CELL // 2, BY - 30), GREEN, True)
        for c in range(cols):
            self.text(str(c + 1), 18, (BX + c * CELL + CELL // 2, BY + rows * CELL + 28), MUTED)
            rect = pygame.Rect(BX + c * CELL, BY - 60, CELL, rows * CELL + 60)
            self.buttons.append((rect, lambda c=c: self.human_drop(c)))

        if not self.result:
            self.button("Hint", 270, 692, 160, self.show_hint)
            self.button("Undo", 450, 692, 160, self.undo)
            self.button("Pause", 630, 692, 160, lambda: self.go("pause"))

    def overlay(self, title, color, items):
        self.buttons = []
        shade = pygame.Surface((self.full_w, H), pygame.SRCALPHA)
        shade.fill((*BG, 170))
        self.full.blit(shade, (0, 0))
        pygame.draw.rect(self.win, PANEL, (230, 190, 440, 360), border_radius=24)
        self.text(title, 40, (450, 255), color, True)
        if self.result:
            self.text(self.joke, 18, (450, 297), MUTED)
        for i, (label, action) in enumerate(items):
            self.button(label, 450, 340 + i * 70, 300, action, on=i == 0)

    def draw(self):
        self.full.fill(BG)
        now = pygame.time.get_ticks()
        for i in range(14):  # floating balloons
            x = int((i * 137) % self.full_w + 18 * math.sin(now / 900 + i))
            y = int(H + 50 - (now * (0.02 + i % 4 * 0.008) + i * 211) % (H + 100))
            pygame.draw.line(self.full, PANEL, (x, y + 20), (x, y + 48), 2)
            pygame.draw.ellipse(self.full, CANDY[i % len(CANDY)], (x - 17, y - 22, 34, 44))
        self.buttons = []
        if self.screen in ("game", "pause"):
            self.draw_game()
        else:
            getattr(self, "draw_" + self.screen)()
        home = ("Main menu", lambda: self.go("menu"))
        if self.screen == "pause":
            self.overlay("Paused", TEXT, [("Resume", lambda: self.go("game")),
                                          ("Restart round", self.new_round), home])
        elif self.screen == "game" and self.result:
            title = "It's a draw" if self.result == "draw" else f"{self.name_of(self.result)} wins!"
            if pygame.time.get_ticks() - self.ended > 1200:  # let the winning line show
                self.overlay(title, COLORS.get(self.result, TEXT),
                             [("Play next round", self.rematch),
                              ("Leaderboard", lambda: self.go("board")), home])
            for p in self.confetti:
                p[1] += p[2]
                pygame.draw.rect(self.full, p[3], (p[0], p[1], 7, 11))

    # ---------- main loop ----------
    def key(self, e):
        if self.screen == "setup" and self.field is not None:
            if e.key == pygame.K_BACKSPACE:
                self.names[self.field] = self.names[self.field][:-1]
            elif e.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                self.field = None
            elif e.unicode.isprintable() and len(self.names[self.field]) < 14:
                self.names[self.field] += e.unicode
        elif e.key == pygame.K_m:
            self.toggle_mute()
        elif self.screen == "game":
            if e.unicode and e.unicode in "1234567":
                self.human_drop(int(e.unicode) - 1)
            elif e.key == pygame.K_h:
                self.show_hint()
            elif e.key == pygame.K_u:
                self.undo()
            elif e.key == pygame.K_ESCAPE:
                self.go("pause")
        elif e.key == pygame.K_ESCAPE:
            self.go("game" if self.screen == "pause" else "menu")

    def run(self):
        self.ended = 0
        while True:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit()
                    return
                if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                    for rect, action in reversed(self.buttons):
                        if rect.collidepoint(e.pos[0] - self.ox, e.pos[1]):
                            action()
                            break
                elif e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif e.type == pygame.KEYDOWN:
                    self.key(e)
            if self.screen == "game":
                if self.anim:
                    self.anim[4] += 2.2
                    self.anim[3] += self.anim[4]
                    if self.anim[3] >= BY + self.anim[1] * CELL + CELL // 2:
                        self.land()
                        if self.result:
                            self.ended = pygame.time.get_ticks()
                elif not self.result and self.ai_turn():
                    if self.ai_answer and self.ai_answer[0] == self.gen:
                        self.thinking = False
                        col, self.ai_answer = self.ai_answer[1], None
                        self.drop(col)
                    elif not self.thinking:
                        self.think()
            self.draw()
            pygame.display.flip()
            self.clock.tick(60)

if __name__ == "__main__":
    Game().run()
