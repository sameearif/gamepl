"""Original pixel/vector arcade art, human controls and optional learned pilots."""

from pathlib import Path
import random

import pygame

from gamepl.games.space_invaders import Config, SHIP_Y, aliens, initial, step
from gamepl.players.space_invaders_players import NeuralPlayer, ProgramPlayer, reference_action

BG, PANEL, TEXT, MUTED = (8, 14, 29), (19, 29, 49), (235, 244, 251), (142, 166, 189)
MINT, CORAL, GOLD = (100, 241, 194), (255, 140, 153), (242, 197, 107)
SPRITES = (
    ("00100000100", "00010001000", "00111111100", "01101110110", "11111111111", "10111111101", "10100000101", "00011011000"),
    ("00011111000", "00111111100", "01111111110", "11011011011", "11111111111", "00100100100", "01011011010", "10100000101"),
    ("00111111100", "01111111110", "11100100111", "11111111111", "00011011000", "00111111100", "01100100110", "10000000001"),
)


class SpaceInvadersWindow:
    def __init__(self, checkpoint=None, program=None):
        pygame.init()
        self.window = pygame.display.set_mode((1000, 900), pygame.RESIZABLE)
        pygame.display.set_caption("GamePL · Space Invaders")
        self.canvas, self.clock, self.fonts = pygame.Surface((1000, 900)), pygame.time.Clock(), {}
        self.scale, self.viewport = 1., self.canvas.get_rect()
        if checkpoint and program:
            raise ValueError("Choose a model or program.")
        default = Path("artifacts/space_invaders/final_run/experiment/teacher_seed_42/01_teacher/policy.pt")
        checkpoint = checkpoint or (default if default.exists() and program is None else None)
        self.learned = None
        if checkpoint or program:
            import torch
            torch.set_num_threads(2)
            self.learned = NeuralPlayer.load(checkpoint) if checkpoint else ProgramPlayer.load(program)
        self.learned_name = "Neural pilot" if checkpoint else "Program pilot"
        self.modes = ["Human", self.learned_name, "Reference pilot"] if self.learned else ["Human", "Reference pilot"]
        self.mode = 0
        self.court = pygame.Rect(80, 156, 480, 640)
        self.buttons = {"pause": pygame.Rect(80, 831, 144, 42), "reset": pygame.Rect(248, 831, 144, 42),
                        "next": pygame.Rect(416, 831, 144, 42), "mode": pygame.Rect(628, 650, 264, 44)}
        rng = random.Random(70091)
        self.stars = [(rng.randrange(480), rng.randrange(640), rng.choice((1, 1, 2)), rng.randrange(40, 100)) for _ in range(90)]
        self.reset()

    def wave_config(self):
        return Config(rows=2 if self.wave == 1 else 3, cols=5 if self.wave == 1 else 6,
                      fleet_speed=min(2.3, 1. + .15 * self.wave), fire_interval=max(25, 75 - self.wave * 6),
                      enemy_shot_speed=min(8., 4.5 + self.wave * .3))

    def reset(self):
        self.wave, self.total_score, self.effects = 1, 0, []
        self.cfg = self.wave_config()
        self.state, self.paused = initial(71001, self.cfg), True

    def activate(self, name):
        if name == "pause":
            self.paused = not self.paused
        elif name == "reset":
            self.reset()
        elif name == "next" and self.state.outcome == "cleared":
            self.total_score += self.state.score
            self.wave += 1
            self.cfg = self.wave_config()
            self.state, self.paused = initial(71000 + self.wave, self.cfg), True
            self.effects = []
        elif name == "mode":
            self.mode = (self.mode + 1) % len(self.modes)

    def advance(self, human_action=2):
        if self.paused or self.state.outcome != "live":
            return
        if self.modes[self.mode] == "Human":
            action = human_action
        elif self.modes[self.mode] == "Reference pilot":
            action = reference_action(self.state, self.cfg)
        else:
            action = self.learned(self.state, self.cfg)
        before = self.state
        self.state = step(before, action, self.cfg)
        for i, x, y in aliens(before, self.cfg):
            if not self.state.alive & (1 << i):
                self.effects.append((x, y, 14))
        self.effects = [(x, y, ttl - 1) for x, y, ttl in self.effects if ttl > 1]

    def text(self, value, size, color, center, mono=False):
        key = size, mono
        if key not in self.fonts:
            self.fonts[key] = pygame.font.SysFont("menlo,dejavusansmono,monospace" if mono else "avenir,dejavusans,arial", size)
        rendered = self.fonts[key].render(value, True, color)
        self.canvas.blit(rendered, rendered.get_rect(center=center))

    def ship(self, x, y, color, scale=1.):
        shape = [(-16, 9), (-16, 1), (-10, 1), (-10, -4), (-4, -4), (-4, -11),
                 (4, -11), (4, -4), (10, -4), (10, 1), (16, 1), (16, 9)]
        pygame.draw.polygon(self.canvas, color, [(round(x + a * scale), round(y + b * scale)) for a, b in shape])
        pygame.draw.rect(self.canvas, TEXT, (x - 2 * scale, y - 5 * scale, 4 * scale, 7 * scale))

    def draw(self):
        self.canvas.fill(BG)
        self.text("G A M E P L   /   O R B I T A L   D E F E N C E", 14, MINT, (500, 31))
        self.text("Space Invaders", 43, TEXT, (500, 80))
        self.text("Hold the line. Light up the last horizon.", 18, MUTED, (500, 123))
        pygame.draw.rect(self.canvas, (4, 8, 19), self.court.move(0, 7), border_radius=18)
        pygame.draw.rect(self.canvas, (9, 17, 34), self.court, border_radius=16)
        pygame.draw.rect(self.canvas, (41, 63, 86), self.court, 1, border_radius=16)
        ox, oy = self.court.topleft
        for x, y, radius, brightness in self.stars:
            pygame.draw.circle(self.canvas, (brightness // 2, brightness // 2 + 10, brightness), (ox + x, oy + y), radius)
        for i, x, y in aliens(self.state, self.cfg):
            row = i // self.cfg.cols
            pattern, color = SPRITES[row % 3], (MINT, GOLD, CORAL)[row % 3]
            for r, line in enumerate(pattern):
                for c, mark in enumerate(line):
                    if mark == "1":
                        dx = c - 5
                        if r == 7 and self.state.tick // 10 % 2:
                            dx += 1 if c < 5 else -1
                        pygame.draw.rect(self.canvas, color, (round(ox + x + dx * 3 - 1), round(oy + y + (r - 4) * 3), 3, 3))
        for b in self.state.shots:
            pygame.draw.rect(self.canvas, (38, 105, 99), (ox + b.x - 3, oy + b.y - 6, 6, 17), border_radius=2)
            pygame.draw.rect(self.canvas, MINT, (ox + b.x - 2, oy + b.y - 5, 4, 10), border_radius=2)
        for b in self.state.enemy_shots:
            pygame.draw.polygon(self.canvas, CORAL, [(ox + b.x, oy + b.y - 6), (ox + b.x + 3, oy + b.y),
                                                  (ox + b.x, oy + b.y + 6), (ox + b.x - 3, oy + b.y)])
        for x, y, ttl in self.effects:
            radius = max(1, 20 - ttl)
            pygame.draw.circle(self.canvas, GOLD, (round(ox + x), round(oy + y)), radius, 2)
            for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
                pygame.draw.rect(self.canvas, CORAL, (ox + x + dx * radius, oy + y + dy * radius, 3, 3))
        if not self.state.immune or self.state.tick // 3 % 2:
            self.ship(ox + self.state.player, oy + SHIP_Y, MINT)
        pygame.draw.line(self.canvas, (46, 100, 92), (ox + 12, oy + 612), (ox + 468, oy + 612), 1)
        pygame.draw.rect(self.canvas, PANEL, (598, 156, 322, 640), border_radius=16)
        self.text("MISSION CONTROL", 14, MINT, (759, 191))
        self.text(f"WAVE {self.wave:02d}", 32, TEXT, (759, 242), True)
        self.text("SCORE", 12, MUTED, (759, 306))
        self.text(f"{self.total_score + self.state.score:06d}", 33, GOLD, (759, 344), True)
        self.text("HULL", 12, MUTED, (759, 404))
        for i in range(3):
            self.ship(709 + i * 50, 442, MINT if i < self.state.lives else (50, 64, 79), .65)
        self.text(f"{self.state.alive.bit_count():02d} HOSTILES", 20, CORAL, (759, 505), True)
        self.text(f"{self.state.tick / 30:05.1f} SECONDS", 15, MUTED, (759, 540), True)
        for j, value in enumerate(("Left / Right or A / D move", "SPACE fires  /  ENTER launches", "P pauses  /  R resets")):
            self.text(value, 14, MUTED, (759, 588 + j * 23))
        for name, rect in self.buttons.items():
            pygame.draw.rect(self.canvas, PANEL if name != "mode" else (38, 59, 76), rect, border_radius=10)
            label = self.modes[self.mode] if name == "mode" else "Resume" if name == "pause" and self.paused else name.title()
            self.text(label, 15, TEXT, rect.center)
        self.text("TAB changes pilot", 13, MUTED, (759, 726))
        self.text("N next wave  /  ESC leave", 13, MUTED, (759, 756))
        if self.paused or self.state.outcome != "live":
            overlay = pygame.Rect(ox + 38, oy + 251, 404, 126)
            pygame.draw.rect(self.canvas, BG, overlay, border_radius=15)
            title = "Ready to defend?" if self.state.outcome == "live" else "Wave cleared!" if self.state.outcome == "cleared" else "Signal lost. Try again."
            subtitle = "ENTER to launch / resume" if self.state.outcome == "live" else "N advances to the next wave" if self.state.outcome == "cleared" else "R starts a fresh mission"
            self.text(title, 23, TEXT, (ox + 240, oy + 292))
            self.text(subtitle, 15, MINT, (ox + 240, oy + 336))
        self.text("Original arcade art  /  One wave at a time", 13, MUTED, (500, 892))
        w, h = self.window.get_size()
        self.scale = min(w / 1000, h / 900)
        size = max(1, int(1000 * self.scale)), max(1, int(900 * self.scale))
        self.viewport = pygame.Rect((w - size[0]) // 2, (h - size[1]) // 2, *size)
        self.window.fill(BG)
        self.window.blit(pygame.transform.smoothscale(self.canvas, size), self.viewport)
        pygame.display.flip()

    def run(self):
        running, accumulator = True, 0.
        while running:
            accumulator += min(.1, self.clock.tick(60) / 1000)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    else:
                        action = {pygame.K_RETURN: "pause", pygame.K_p: "pause", pygame.K_r: "reset",
                                  pygame.K_n: "next", pygame.K_TAB: "mode"}.get(event.key)
                        if action:
                            self.activate(action)
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    point = ((event.pos[0] - self.viewport.x) / self.scale, (event.pos[1] - self.viewport.y) / self.scale)
                    for name, rect in self.buttons.items():
                        if rect.collidepoint(point):
                            self.activate(name)
            keys = pygame.key.get_pressed()
            move = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(keys[pygame.K_LEFT] or keys[pygame.K_a])
            human = (move + 1) * 2 + int(keys[pygame.K_SPACE])
            while accumulator >= 1 / 30:
                self.advance(human)
                accumulator -= 1 / 30
            self.draw()
        pygame.quit()
