"""Original vector-art KRK endgame studio; human, learned and certified modes."""

from collections import Counter
from pathlib import Path

import pygame

from gamepl.games.chess import (Move, State, apply_unchecked, in_check, legal_moves, move_name,
                               parse_fen, terminal)
from gamepl.research.chess.tablebase import Tablebase

BG, PANEL, TEXT, MUTED = (15, 22, 33), (25, 36, 49), (239, 242, 235), (150, 166, 178)
MINT, GOLD, CORAL = (104, 226, 188), (235, 193, 113), (239, 145, 132)
POSITIONS = (State(18, 0, 63), State(37, 17, 54), State(44, 8, 60), State(41, 7, 56))


class ChessWindow:
    def __init__(self, tablebase=None, checkpoint=None, program=None, fen=None):
        pygame.init()
        self.window = pygame.display.set_mode((1000, 880), pygame.RESIZABLE)
        pygame.display.set_caption("GamePL · Chess Endgames")
        self.canvas, self.clock, self.fonts = pygame.Surface((1000, 880)), pygame.time.Clock(), {}
        self.scale, self.viewport = 1., self.canvas.get_rect()
        default = Path("artifacts/chess/final_run/experiment")
        tablebase = Path(tablebase) if tablebase else default / "00_reference/tablebase.npz"
        self.table = Tablebase.load(tablebase)
        self.model = None
        if checkpoint and program:
            raise ValueError("Choose a checkpoint or an extracted program.")
        if checkpoint is None and program is None and (default / "teacher_seed_42/01_teacher/policy.pt").exists():
            checkpoint = default / "teacher_seed_42/01_teacher/policy.pt"
        if checkpoint or program:
            import torch
            from gamepl.players.chess_players import NeuralValue, ProgramValue
            torch.set_num_threads(2)
            self.model = NeuralValue.load(checkpoint) if checkpoint else ProgramValue.load(program)
        self.positions = (parse_fen(fen),) if fen else POSITIONS
        self.index, self.mode = 0, "human"
        self.board = pygame.Rect(92, 194, 592, 592)
        self.buttons = {"undo": pygame.Rect(92, 817, 136, 38), "reset": pygame.Rect(244, 817, 136, 38),
                        "next": pygame.Rect(396, 817, 136, 38), "hint": pygame.Rect(548, 817, 136, 38),
                        "mode": pygame.Rect(723, 672, 238, 42)}
        self.load()

    def load(self):
        self.state = self.positions[self.index]
        self.history, self.moves, self.selected, self.hint = [self.state], [], None, None
        self.message, self.claimed, self.last_tick = "Bring your king into the plan.", False, pygame.time.get_ticks()

    def result(self):
        result = terminal(self.state)
        if result:
            return result.replace("_", " ")
        if self.claimed:
            return "draw claimed"
        if Counter(self.history)[self.state] >= 5 or len(self.moves) >= 150:
            return "automatic draw"
        return None

    def make_move(self, move):
        if self.result() or move not in legal_moves(self.state):
            return
        self.moves.append(move)
        self.state = apply_unchecked(self.state, move)
        self.history.append(self.state)
        self.selected, self.hint, self.last_tick = None, None, pygame.time.get_ticks()
        self.message = "Check." if in_check(self.state) else "Give the king less room."

    def activate(self, name):
        if name == "reset":
            self.load()
        elif name == "next":
            self.index = (self.index + 1) % len(self.positions)
            self.load()
        elif name == "undo" and self.moves:
            count = min(2 if self.state.turn == 0 else 1, len(self.moves))
            del self.moves[-count:]
            del self.history[-count:]
            self.state = self.history[-1]
            self.selected, self.hint, self.claimed = None, None, False
        elif name == "hint" and not self.result():
            self.hint = self.table.optimal_moves(self.state)[0]
            self.message = "Exact hint: " + move_name(self.hint)
        elif name == "mode":
            modes = ("human", "learned", "certified") if self.model else ("human", "exact demo")
            self.mode = modes[(modes.index(self.mode) + 1) % len(modes)]
            self.last_tick = pygame.time.get_ticks()

    def click_square(self, square):
        if self.result() or self.state.turn != 0 or self.mode != "human":
            return
        if square in (self.state.white_king, self.state.rook):
            self.selected = square
        elif self.selected is not None:
            piece = "K" if self.selected == self.state.white_king else "R"
            move = Move(piece, square)
            if move in legal_moves(self.state):
                self.make_move(move)

    def tick_ai(self, now):
        if self.result() or now - self.last_tick < 400:
            return
        if self.state.turn == 1:
            if Counter(self.history)[self.state] >= 3 or len(self.moves) >= 100:
                self.claimed = True
            else:
                self.make_move(self.table.optimal_moves(self.state)[0])
        elif self.mode != "human":
            if self.mode == "exact demo":
                move = self.table.optimal_moves(self.state)[0]
            else:
                from gamepl.players.chess_players import choose
                move = choose(self.model, self.state, self.table if self.mode == "certified" else None,
                              self.mode == "certified", self.history)
            self.make_move(move)

    def text(self, value, size, color, center):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont("avenir,dejavusans,arial", size)
        image = self.fonts[size].render(value, True, color)
        self.canvas.blit(image, image.get_rect(center=center))

    def piece(self, square, kind):
        x = self.board.x + square % 8 * 74 + 37
        y = self.board.y + (7 - square // 8) * 74 + 37
        fill, outline = ((242, 233, 210), (93, 92, 83)) if kind != "k" else ((38, 51, 65), (183, 202, 210))
        pygame.draw.ellipse(self.canvas, (39, 48, 49), (x - 24, y + 18, 48, 13))
        if kind == "R":
            body = [(x - 18, y - 16), (x + 18, y - 16), (x + 12, y + 17), (x - 12, y + 17)]
            pygame.draw.polygon(self.canvas, fill, body)
            pygame.draw.polygon(self.canvas, outline, body, 2)
            for dx in (-17, -5, 7):
                pygame.draw.rect(self.canvas, fill, (x + dx, y - 28, 10, 17), border_radius=1)
                pygame.draw.rect(self.canvas, outline, (x + dx, y - 28, 10, 17), 1)
            pygame.draw.line(self.canvas, outline, (x - 17, y - 10), (x + 17, y - 10), 2)
        else:
            body = [(x - 17, y + 17), (x - 11, y - 7), (x + 11, y - 7), (x + 17, y + 17)]
            pygame.draw.polygon(self.canvas, fill, body)
            pygame.draw.polygon(self.canvas, outline, body, 2)
            pygame.draw.circle(self.canvas, fill, (x, y - 9), 12)
            pygame.draw.circle(self.canvas, outline, (x, y - 9), 12, 2)
            pygame.draw.line(self.canvas, outline, (x, y - 33), (x, y - 14), 7)
            pygame.draw.line(self.canvas, outline, (x - 7, y - 26), (x + 7, y - 26), 7)
            pygame.draw.line(self.canvas, fill, (x, y - 32), (x, y - 15), 3)
            pygame.draw.line(self.canvas, fill, (x - 6, y - 26), (x + 6, y - 26), 3)
        pygame.draw.rect(self.canvas, fill, (x - 22, y + 17, 44, 9), border_radius=4)
        pygame.draw.rect(self.canvas, outline, (x - 22, y + 17, 44, 9), 2, border_radius=4)

    def draw(self):
        self.canvas.fill(BG)
        self.text("G A M E P L   /   E N D G A M E   S T U D I O", 14, MINT, (500, 31))
        self.text("Chess", 48, TEXT, (500, 80))
        self.text("King + rook versus king. A little material. A precise finish.", 18, MUTED, (500, 126))
        self.text("WHITE / YOU", 13, GOLD, (186, 164))
        self.text("BLACK / EXACT DEFENCE", 13, MUTED, (583, 164))
        candidates = []
        if self.selected is not None:
            piece = "K" if self.selected == self.state.white_king else "R"
            candidates = [m.destination for m in legal_moves(self.state) if m.piece == piece]
        for square in range(64):
            file, rank = square % 8, square // 8
            rect = pygame.Rect(self.board.x + file * 74, self.board.y + (7 - rank) * 74, 74, 74)
            color = (184, 196, 177) if (file + rank) % 2 else (84, 115, 106)
            pygame.draw.rect(self.canvas, color, rect)
            if square == self.selected:
                pygame.draw.rect(self.canvas, GOLD, rect, 4)
            if square in candidates:
                pygame.draw.circle(self.canvas, (48, 86, 75), rect.center, 7)
            if self.hint and square == self.hint.destination:
                pygame.draw.rect(self.canvas, MINT, rect.inflate(-6, -6), 4)
            if square == self.state.black_king and in_check(self.state):
                pygame.draw.rect(self.canvas, CORAL, rect, 4)
        self.piece(self.state.white_king, "K")
        if self.state.rook >= 0:
            self.piece(self.state.rook, "R")
        self.piece(self.state.black_king, "k")
        for i in range(8):
            self.text("abcdefgh"[i], 13, MUTED, (self.board.x + 37 + i * 74, 800))
            self.text(str(8 - i), 13, MUTED, (76, self.board.y + 37 + i * 74))
        pygame.draw.rect(self.canvas, PANEL, (709, 194, 266, 592), border_radius=16)
        self.text("THE POSITION", 14, MINT, (842, 226))
        self.text(f"{self.index + 1:02d} / {len(self.positions):02d}", 32, TEXT, (842, 269))
        distance = self.table.distance(self.state)
        self.text("EXACT REFERENCE", 12, MUTED, (842, 323))
        self.text("Draw" if distance is None else f"Mate in {distance} plies", 21, GOLD, (842, 357))
        self.text("White to move" if self.state.turn == 0 else "Black to move", 18, TEXT, (842, 414))
        self.text(f"{len(self.moves)} plies played", 14, MUTED, (842, 445))
        result = self.result()
        self.text(result.title() if result else self.message, 16, MINT if result else MUTED, (842, 501))
        for j, value in enumerate(("Human: click a piece,", "then a highlighted square.", "H = exact hint  /  U = undo", "D = claim an available draw")):
            self.text(value, 13, MUTED, (842, 552 + j * 25))
        for name, rect in self.buttons.items():
            pygame.draw.rect(self.canvas, PANEL if name != "mode" else (43, 61, 72), rect, border_radius=10)
            self.text(self.mode.title() if name == "mode" else name.title(), 15, TEXT, rect.center)
        self.text("A cycles play mode", 13, MUTED, (842, 738))
        self.text("R reset  /  N next  /  Esc leave", 12, MUTED, (842, 765))
        w, h = self.window.get_size()
        self.scale = min(w / 1000, h / 880)
        size = max(1, int(1000 * self.scale)), max(1, int(880 * self.scale))
        self.viewport = pygame.Rect((w - size[0]) // 2, (h - size[1]) // 2, *size)
        self.window.fill(BG)
        self.window.blit(pygame.transform.smoothscale(self.canvas, size), self.viewport)
        pygame.display.flip()

    def run(self):
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_d and (Counter(self.history)[self.state] >= 3 or len(self.moves) >= 100):
                        self.claimed = True
                    else:
                        action = {pygame.K_r: "reset", pygame.K_n: "next", pygame.K_h: "hint", pygame.K_u: "undo", pygame.K_a: "mode"}.get(event.key)
                        if action:
                            self.activate(action)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    point = ((event.pos[0] - self.viewport.x) / self.scale, (event.pos[1] - self.viewport.y) / self.scale)
                    if self.board.collidepoint(point):
                        self.click_square((7 - int((point[1] - self.board.y) // 74)) * 8 + int((point[0] - self.board.x) // 74))
                    for name, rect in self.buttons.items():
                        if rect.collidepoint(point):
                            self.activate(name)
            self.tick_ai(pygame.time.get_ticks())
            self.draw()
            self.clock.tick(60)
        pygame.quit()
