"""Original neon-court Pong, human versus a neural, program or reference player."""

from pathlib import Path

import pygame

from gamepl.games.pong import HEIGHT, PADDLE_HALF, PADDLE_WIDTH, PADDLE_X, BALL_RADIUS, mirror, reference_action, serve, step

BG, PANEL, TEXT, MUTED = (12, 18, 30), (23, 33, 49), (239, 246, 250), (143, 162, 183)
MINT, CORAL = (90, 234, 197), (255, 149, 139)


class PongWindow:
    def __init__(self, checkpoint=None, program=None):
        pygame.init()
        self.window = pygame.display.set_mode((1000, 800), pygame.RESIZABLE)
        pygame.display.set_caption("GamePL · Pong")
        self.canvas, self.clock, self.fonts = pygame.Surface((1000, 800)), pygame.time.Clock(), {}
        self.scale, self.viewport = 1., self.canvas.get_rect()
        if checkpoint and program:
            raise ValueError("Choose one AI checkpoint or program.")
        if checkpoint is None and program is None:
            saved = Path("artifacts/pong/final_run/experiment/teacher_seed_42/01_teacher/policy.pt")
            checkpoint = saved if saved.exists() else None
        if checkpoint:
            from gamepl.players.pong_players import NeuralPlayer
            import torch
            torch.set_num_threads(2)
            self.ai, self.ai_name = NeuralPlayer.load(checkpoint), "NEURAL"
        elif program:
            from gamepl.players.pong_players import ProgramPlayer
            self.ai, self.ai_name = ProgramPlayer.load(program), "PROGRAM"
        else:
            self.ai, self.ai_name = reference_action, "PREDICTIVE"
        self.court = pygame.Rect(60, 202, 880, 550)
        self.buttons = {"pause": pygame.Rect(395, 155, 100, 32), "reset": pygame.Rect(505, 155, 100, 32)}
        self.reset()

    def reset(self):
        self.scores, self.serves = [0, 0], 0
        self.state, self.paused, self.trail = serve(4901), True, []
        self.message = "Make the first move."
        self.delay_until = 0

    def toggle_pause(self):
        if max(self.scores) < 7:
            self.paused = not self.paused
            self.message = "Take your time." if self.paused else "Read the bounce. Find your rhythm."

    def advance(self, action):
        if self.paused or max(self.scores) >= 7:
            return
        self.state = step(self.state, action, self.ai(mirror(self.state)))
        self.trail = (self.trail + [(self.state.x, self.state.y)])[-12:]
        if self.state.point:
            self.scores[0 if self.state.point == 1 else 1] += 1
            self.serves += 1
            self.trail = []
            self.state = serve(4901 + self.serves)
            self.delay_until = pygame.time.get_ticks() + 750
            if max(self.scores) >= 7:
                self.paused = True
                self.message = "Your court. Your win." if self.scores[0] == 7 else "A good rally. Play again?"

    def text(self, value, size, color, center):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont("avenir,dejavusans,arial", size)
        surface = self.fonts[size].render(value, True, color)
        self.canvas.blit(surface, surface.get_rect(center=center))

    def draw(self):
        self.canvas.fill(BG)
        self.text("G A M E P L   /   A F T E R   H O U R S", 14, MINT, (500, 27))
        self.text("Pong", 45, TEXT, (500, 70))
        self.text("YOU", 14, MINT, (250, 86))
        self.text(str(self.scores[0]), 46, TEXT, (250, 127))
        self.text(self.ai_name, 14, CORAL, (750, 86))
        self.text(str(self.scores[1]), 46, TEXT, (750, 127))
        self.text("FIRST TO SEVEN", 12, MUTED, (500, 122))
        for name, rect in self.buttons.items():
            pygame.draw.rect(self.canvas, PANEL, rect, border_radius=9)
            self.text("Resume" if name == "pause" and self.paused else name.title(), 14, TEXT, rect.center)
        pygame.draw.rect(self.canvas, (7, 12, 22), self.court.move(0, 6), border_radius=20)
        pygame.draw.rect(self.canvas, (19, 30, 45), self.court, border_radius=18)
        pygame.draw.rect(self.canvas, (39, 57, 75), self.court, 1, border_radius=18)
        for y in range(self.court.y + 20, self.court.bottom - 20, 28):
            pygame.draw.line(self.canvas, (46, 64, 80), (500, y), (500, y + 12), 2)
        pygame.draw.circle(self.canvas, (33, 49, 66), self.court.center, 65, 1)
        for i, (x, y) in enumerate(self.trail):
            color = (28 + i * 5, 48 + i * 6, 62 + i * 6)
            pygame.draw.circle(self.canvas, color, (round(self.court.x + x * 880), round(self.court.y + y * 880)), max(2, i // 2))
        for x, center, color in ((PADDLE_X, self.state.left, MINT), (1 - PADDLE_X, self.state.right, CORAL)):
            rect = pygame.Rect(round(self.court.x + (x - PADDLE_WIDTH / 2) * 880),
                               round(self.court.y + (center - PADDLE_HALF) * 880), round(PADDLE_WIDTH * 880), round(2 * PADDLE_HALF * 880))
            pygame.draw.rect(self.canvas, color, rect, border_radius=7)
            pygame.draw.line(self.canvas, TEXT, (rect.centerx, rect.y + 14), (rect.centerx, rect.bottom - 14), 1)
        center = round(self.court.x + self.state.x * 880), round(self.court.y + self.state.y * 880)
        glow = pygame.Surface((50, 50), pygame.SRCALPHA)
        pygame.draw.circle(glow, (143, 234, 231, 35), (25, 25), 21)
        pygame.draw.circle(glow, (143, 234, 231, 65), (25, 25), 14)
        self.canvas.blit(glow, (center[0] - 25, center[1] - 25))
        pygame.draw.circle(self.canvas, TEXT, center, round(BALL_RADIUS * 880))
        if self.paused:
            overlay = pygame.Rect(290, 412, 420, 130)
            pygame.draw.rect(self.canvas, BG, overlay, border_radius=18)
            pygame.draw.rect(self.canvas, (49, 74, 91), overlay, 1, border_radius=18)
            self.text(self.message, 22, TEXT, (500, 452))
            self.text("R for a new match" if max(self.scores) >= 7 else "SPACE to play / pause", 15, MINT, (500, 499))
        self.text("W / S or Up / Down move    ·    SPACE pause    ·    R new match    ·    ESC leave", 15, MUTED, (500, 779))
        w, h = self.window.get_size()
        self.scale = min(w / 1000, h / 800)
        size = max(1, int(1000 * self.scale)), max(1, int(800 * self.scale))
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
                    elif event.key == pygame.K_SPACE:
                        self.toggle_pause()
                    elif event.key == pygame.K_r:
                        self.reset()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    point = ((event.pos[0] - self.viewport.x) / self.scale, (event.pos[1] - self.viewport.y) / self.scale)
                    for name, rect in self.buttons.items():
                        if rect.collidepoint(point):
                            self.reset() if name == "reset" else self.toggle_pause()
            keys = pygame.key.get_pressed()
            action = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])
            if pygame.time.get_ticks() >= self.delay_until:
                self.advance(action)
            self.draw()
            self.clock.tick(60)
        pygame.quit()
