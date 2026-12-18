"""Resizable original vector-art Sokoban: crates, goals, undo and exact hints."""

from pathlib import Path

import pygame

from gamepl.games.sokoban import ACTIONS, parse_level, solved, step
from gamepl.research.sokoban.solver import solution

LEVELS = (
    "######\n# . .#\n# $ $#\n# @  #\n#    #\n######",
    "######\n#    #\n# .$ #\n# $ .#\n# @  #\n######",
    "######\n#    #\n# $$ #\n# @  #\n# . .#\n######",
)
BG, PANEL, TEXT, MUTED = (14, 21, 32), (24, 35, 49), (238, 244, 246), (150, 171, 186)
MINT, AMBER = (97, 228, 185), (237, 182, 99)


class SokobanWindow:
    def __init__(self, level_path=None):
        self.layouts = LEVELS if level_path is None else (Path(level_path).read_text().rstrip("\n"),)
        for text in self.layouts:
            level, _ = parse_level(text)
            if (level.width, level.height) != (6, 6):
                raise ValueError("The pilot's graphical window accepts 6x6 levels.")
        pygame.init()
        self.window = pygame.display.set_mode((860, 900), pygame.RESIZABLE)
        pygame.display.set_caption("GamePL · Sokoban")
        self.canvas = pygame.Surface((860, 900))
        self.clock, self.fonts = pygame.time.Clock(), {}
        self.buttons = {"previous": pygame.Rect(88, 792, 115, 42), "undo": pygame.Rect(218, 792, 130, 42),
                        "reset": pygame.Rect(363, 792, 130, 42), "hint": pygame.Rect(508, 792, 130, 42),
                        "next": pygame.Rect(653, 792, 115, 42)}
        self.index = 0
        self.load()

    def load(self):
        self.level, self.initial = parse_level(self.layouts[self.index], f"Warehouse {self.index + 1:02d}")
        self.state, self.history, self.moves, self.pushes = self.initial, [], 0, 0
        self.message = "Place every crate on a glowing dock."

    def move(self, action):
        if solved(self.level, self.state):
            return
        following = step(self.level, self.state, action)
        if following is not None:
            self.history.append((self.state, self.moves, self.pushes))
            self.pushes += self.state.boxes != following.boxes
            self.moves += 1
            self.state = following
            self.message = "All cargo delivered. Beautifully done." if solved(self.level, self.state) else "One move at a time. Undo is always here."

    def activate(self, name):
        if name == "undo" and self.history:
            self.state, self.moves, self.pushes = self.history.pop()
            self.message = "A fresh perspective."
        elif name == "reset":
            self.load()
        elif name in ("previous", "next"):
            self.index = (self.index + (1 if name == "next" else -1)) % len(self.layouts)
            self.load()
        elif name == "hint":
            path = solution(self.level, self.state)
            self.message = ("Hint: move " + ACTIONS[path[0]] + f". {len(path)} moves to go." if path else
                            "All cargo delivered." if path == [] else "This position is stuck. Undo a push or reset.")

    def text(self, value, size, color, center):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont("avenir,dejavusans,arial", size)
        rendered = self.fonts[size].render(value, True, color)
        self.canvas.blit(rendered, rendered.get_rect(center=center))

    def draw(self):
        self.canvas.fill(BG)
        self.text("G A M E P L   /   T H E   W A R E H O U S E", 15, MINT, (430, 38))
        self.text("Sokoban", 52, TEXT, (430, 88))
        self.text("A little space. A careful plan.", 19, MUTED, (430, 135))
        for x, title, value in ((90, "WAREHOUSE", f"{self.index + 1:02d} / {len(self.layouts):02d}"),
                                (325, "MOVES", str(self.moves)), (560, "PUSHES", str(self.pushes))):
            pygame.draw.rect(self.canvas, PANEL, (x, 166, 210, 72), border_radius=15)
            self.text(title, 13, MUTED, (x + 105, 185))
            self.text(value, 25, TEXT, (x + 105, 215))
        pygame.draw.rect(self.canvas, (8, 13, 22), (142, 262, 576, 472), border_radius=23)
        tile, ox, oy = 70, 220, 282
        for cell in range(36):
            r, c = divmod(cell, 6)
            rect = pygame.Rect(ox + c * tile, oy + r * tile, tile - 3, tile - 3)
            if cell not in self.level.floor:
                pygame.draw.rect(self.canvas, (44, 62, 77), rect, border_radius=9)
                pygame.draw.line(self.canvas, (65, 86, 101), (rect.x + 10, rect.y + 5), (rect.right - 10, rect.y + 5), 2)
                pygame.draw.line(self.canvas, (29, 43, 59), (rect.x + 8, rect.bottom - 4), (rect.right - 8, rect.bottom - 4), 3)
                continue
            pygame.draw.rect(self.canvas, (28, 42, 53), rect, border_radius=7)
            pygame.draw.circle(self.canvas, (42, 57, 66), rect.center, 2)
            if cell in self.level.goals:
                pygame.draw.circle(self.canvas, (34, 78, 72), rect.center, 26)
                pygame.draw.circle(self.canvas, MINT, rect.center, 21, 2)
                pygame.draw.circle(self.canvas, MINT, rect.center, 6)
            if cell in self.state.boxes:
                box = rect.inflate(-15, -15)
                color = MINT if cell in self.level.goals else AMBER
                shadow = box.move(0, 5)
                pygame.draw.rect(self.canvas, (9, 19, 25), shadow, border_radius=8)
                pygame.draw.rect(self.canvas, color, box, border_radius=7)
                pygame.draw.rect(self.canvas, (69, 96, 79) if cell in self.level.goals else (152, 102, 52), box.inflate(-10, -10), 2, border_radius=3)
                inner = box.inflate(-16, -16)
                ink = (45, 113, 93) if cell in self.level.goals else (174, 118, 56)
                pygame.draw.line(self.canvas, ink, inner.topleft, inner.bottomright, 3)
                pygame.draw.line(self.canvas, ink, inner.topright, inner.bottomleft, 3)
            if cell == self.state.player:
                x, y = rect.center
                pygame.draw.ellipse(self.canvas, (10, 24, 32), (x - 24, y + 10, 48, 22))
                pygame.draw.rect(self.canvas, (91, 157, 215), (x - 20, y - 12, 40, 37), border_radius=12)
                pygame.draw.circle(self.canvas, (245, 208, 165), (x, y - 17), 15)
                pygame.draw.rect(self.canvas, (220, 238, 248), (x - 17, y - 28, 34, 12), border_radius=5)
                pygame.draw.circle(self.canvas, (32, 46, 57), (x + 5, y - 15), 2)
        self.text(self.message, 18, MINT if solved(self.level, self.state) else TEXT, (430, 760))
        for name, rect in self.buttons.items():
            pygame.draw.rect(self.canvas, PANEL, rect, border_radius=11)
            self.text(name.title(), 16, TEXT, rect.center)
        self.text("Arrow keys / WASD move    ·    Z undo    ·    R reset    ·    H hint", 15, MUTED, (430, 864))
        w, h = self.window.get_size()
        self.scale = min(w / 860, h / 900)
        size = (max(1, int(860 * self.scale)), max(1, int(900 * self.scale)))
        self.viewport = pygame.Rect((w - size[0]) // 2, (h - size[1]) // 2, *size)
        self.window.fill(BG)
        self.window.blit(pygame.transform.smoothscale(self.canvas, size), self.viewport)
        pygame.display.flip()

    def run(self):
        keys = {pygame.K_UP: 0, pygame.K_w: 0, pygame.K_RIGHT: 1, pygame.K_d: 1,
                pygame.K_DOWN: 2, pygame.K_s: 2, pygame.K_LEFT: 3, pygame.K_a: 3}
        running = True
        while running:
            self.draw()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key in keys:
                        self.move(keys[event.key])
                    elif event.key in (pygame.K_z, pygame.K_r, pygame.K_h):
                        self.activate({pygame.K_z: "undo", pygame.K_r: "reset", pygame.K_h: "hint"}[event.key])
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    x, y = event.pos
                    point = ((x - self.viewport.x) / self.scale, (y - self.viewport.y) / self.scale)
                    for name, rect in self.buttons.items():
                        if rect.collidepoint(point):
                            self.activate(name)
            self.clock.tick(60)
        pygame.quit()


def play(level_path=None):
    SokobanWindow(level_path).run()
