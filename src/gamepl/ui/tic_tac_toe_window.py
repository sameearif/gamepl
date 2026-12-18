"""Animated local two-player interface with crisp, code-drawn pieces."""

import math

import pygame

from gamepl.games.tic_tac_toe import LocalGame, WINNING_LINES, finished, winner

BACKGROUND = (14, 19, 32)
PANEL = (23, 31, 48)
CELL = (30, 40, 59)
TEXT = (239, 244, 252)
MUTED = (145, 162, 187)
MINT = (92, 232, 197)
CORAL = (255, 151, 137)


class TicTacToeWindow:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((820, 900), pygame.RESIZABLE)
        pygame.display.set_caption("GamePL · Tic-tac-toe")
        self.canvas = pygame.Surface((820, 900))
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self.game = LocalGame()
        self.scores = {1: 0, -1: 0, 0: 0}
        self.round_number = 1
        self.move_times = {}
        self.cells = [pygame.Rect(171 + index % 3 * 164, 292 + index // 3 * 164, 150, 150)
                      for index in range(9)]
        self.buttons = {"round": pygame.Rect(264, 846, 180, 38),
                        "reset": pygame.Rect(458, 846, 98, 38)}
        self.scale = 1.0
        self.viewport = pygame.Rect(0, 0, 820, 900)

    def text(self, message, size, color, position):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont("avenir,dejavusans,arial", size)
        rendered = self.fonts[size].render(message, True, color)
        self.canvas.blit(rendered, rendered.get_rect(center=position))

    def mark(self, player, center, radius=37, progress=1.0, color=None):
        color = color or (MINT if player == 1 else CORAL)
        x, y = center
        if player == 1:
            for first, second in [((-1, -1), (1, 1)), ((1, -1), (-1, 1))]:
                start = (x + first[0] * radius, y + first[1] * radius)
                end = (x + (first[0] + (second[0] - first[0]) * progress) * radius,
                       y + (first[1] + (second[1] - first[1]) * progress) * radius)
                pygame.draw.line(self.canvas, color, start, end, 9)
                pygame.draw.circle(self.canvas, color, start, 4)
                pygame.draw.circle(self.canvas, color, end, 4)
        elif progress >= 1:
            pygame.draw.circle(self.canvas, color, center, radius, 9)
        elif progress > 0:
            bounds = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
            pygame.draw.arc(self.canvas, color, bounds, -math.pi / 2,
                            -math.pi / 2 + math.tau * progress, 9)

    def pointer(self):
        x, y = pygame.mouse.get_pos()
        return ((x - self.viewport.x) / self.scale, (y - self.viewport.y) / self.scale)

    def new_round(self, reset_scores=False):
        self.round_number = 1 if reset_scores else self.round_number + 1
        if reset_scores:
            self.scores = {1: 0, -1: 0, 0: 0}
        self.game = LocalGame(turn=1 if self.round_number % 2 else -1)
        self.move_times.clear()

    def choose_cell(self, index):
        if self.game.play(index):
            self.move_times[index] = pygame.time.get_ticks()
            if finished(self.game.board):
                self.scores[winner(self.game.board)] += 1

    def draw(self):
        width, height = self.window.get_size()
        self.scale = min(max(1, width) / 820, max(1, height) / 900)
        size = (max(1, round(820 * self.scale)), max(1, round(900 * self.scale)))
        self.viewport = pygame.Rect((width - size[0]) // 2, (height - size[1]) // 2, *size)
        mouse = self.pointer()
        self.canvas.fill(BACKGROUND)
        self.text("G A M E P L   /   L O C A L   P L A Y", 15, MINT, (410, 46))
        self.text("Tic-tac-toe", 52, TEXT, (410, 99))
        self.text("A little strategy. A worthy rival.", 18, MUTED, (410, 143))
        for x, player, title, color in [(155, 1, "PLAYER X", MINT),
                                       (329, 0, "DRAWS", MUTED), (503, -1, "PLAYER O", CORAL)]:
            pygame.draw.rect(self.canvas, PANEL, (x, 182, 162, 79), border_radius=16)
            self.text(title, 13, color, (x + 81, 203))
            self.text(str(self.scores[player]), 27, TEXT, (x + 81, 235))
        self.text(f"ROUND {self.round_number:02}  /  R: new round  /  Esc: quit", 13, MUTED, (410, 266))
        pygame.draw.rect(self.canvas, (8, 13, 24), (151, 280, 518, 510), border_radius=25)
        pygame.draw.rect(self.canvas, PANEL, (151, 272, 518, 510), border_radius=25)
        result = winner(self.game.board)
        winning_line = next((line for line in WINNING_LINES if result and
                             all(self.game.board[index] == result for index in line)), ())
        now = pygame.time.get_ticks()
        for index, rectangle in enumerate(self.cells):
            hover = rectangle.collidepoint(mouse) and not finished(self.game.board)
            color = (37, 65, 66) if index in winning_line else (39, 53, 74) if hover else CELL
            pygame.draw.rect(self.canvas, color, rectangle, border_radius=17)
            player = self.game.board[index]
            if player:
                elapsed = min(1.0, (now - self.move_times[index]) / 190)
                self.mark(player, rectangle.center, progress=1 - (1 - elapsed) ** 3)
            elif hover:
                self.mark(self.game.turn, rectangle.center, radius=28, color=(69, 90, 111))
        if winning_line:
            pygame.draw.line(self.canvas, MINT if result == 1 else CORAL,
                             self.cells[winning_line[0]].center, self.cells[winning_line[-1]].center, 4)
        if result:
            status = f"Player {'X' if result == 1 else 'O'} wins. Well played!"
        elif finished(self.game.board):
            status = "A perfect standoff. Play again?"
        else:
            status = f"Player {'X' if self.game.turn == 1 else 'O'}, your move."
        self.text(status, 23, TEXT, (410, 814))
        for name, rectangle in self.buttons.items():
            pygame.draw.rect(self.canvas, MINT if name == "round" else PANEL, rectangle, border_radius=10)
            if rectangle.collidepoint(mouse):
                pygame.draw.rect(self.canvas, TEXT, rectangle, 1, border_radius=10)
            label = ("Play again" if finished(self.game.board) else "New round") if name == "round" else "Reset all"
            self.text(label, 16 if name == "round" else 14, BACKGROUND if name == "round" else MUTED, rectangle.center)
        self.window.fill(BACKGROUND)
        self.window.blit(pygame.transform.smoothscale(self.canvas, size), self.viewport)
        pygame.display.flip()

    def run(self):
        running = True
        try:
            while running:
                self.draw()
                for event in pygame.event.get():
                    if event.type == pygame.QUIT:
                        running = False
                    elif event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_ESCAPE:
                            running = False
                        elif event.key == pygame.K_r:
                            self.new_round()
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mouse = self.pointer()
                        if self.buttons["round"].collidepoint(mouse):
                            self.new_round()
                        elif self.buttons["reset"].collidepoint(mouse):
                            self.new_round(reset_scores=True)
                        else:
                            for index, rectangle in enumerate(self.cells):
                                if rectangle.collidepoint(mouse):
                                    self.choose_cell(index)
                                    break
                self.clock.tick(60)
        finally:
            pygame.quit()


def play():
    TicTacToeWindow().run()
