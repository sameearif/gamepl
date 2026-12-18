"""Resizable two-player Connect Four with animated disc drops."""

import pygame

from gamepl.games.connect_four import EMPTY_BOARD, WINNING_LINES, drop_disc, finished, landing_cell, legal_moves, winner

BACKGROUND, PANEL = (14, 19, 32), (23, 31, 48)
TEXT, MUTED = (239, 244, 252), (145, 162, 187)
MINT, CORAL = (92, 232, 197), (255, 151, 137)


class ConnectFourWindow:
    def __init__(self):
        pygame.init()
        self.window = pygame.display.set_mode((900, 920), pygame.RESIZABLE)
        pygame.display.set_caption("GamePL · Connect Four")
        self.canvas = pygame.Surface((900, 920))
        self.clock = pygame.time.Clock()
        self.fonts = {}
        self.board, self.turn, self.round = EMPTY_BOARD, 1, 1
        self.scores = {1: 0, -1: 0, 0: 0}
        self.animation = None
        self.scale = 1.
        self.viewport = pygame.Rect(0, 0, 900, 920)
        self.buttons = {"round": pygame.Rect(270, 858, 210, 40), "reset": pygame.Rect(500, 858, 130, 40)}

    def text(self, value, size, color, center):
        if size not in self.fonts:
            self.fonts[size] = pygame.font.SysFont("avenir,dejavusans,arial", size)
        image = self.fonts[size].render(value, True, color)
        self.canvas.blit(image, image.get_rect(center=center))

    def pointer(self):
        x, y = pygame.mouse.get_pos()
        return ((x - self.viewport.x) / self.scale, (y - self.viewport.y) / self.scale)

    def restart(self, reset=False):
        self.round = 1 if reset else self.round + 1
        self.board, self.turn = EMPTY_BOARD, 1 if self.round % 2 else -1
        self.animation = None
        if reset:
            self.scores = {1: 0, -1: 0, 0: 0}

    def drop(self, column):
        if self.animation or column not in legal_moves(self.board):
            return
        cell = landing_cell(self.board, column)
        mark = self.turn
        self.board = drop_disc(self.board, column, mark)
        self.animation = (cell, mark, pygame.time.get_ticks())
        if finished(self.board):
            self.scores[winner(self.board)] += 1
        else:
            self.turn = -mark

    def draw(self):
        width, height = self.window.get_size()
        self.scale = min(max(1, width) / 900, max(1, height) / 920)
        size = (max(1, round(900 * self.scale)), max(1, round(920 * self.scale)))
        self.viewport = pygame.Rect((width - size[0]) // 2, (height - size[1]) // 2, *size)
        mouse = self.pointer()
        hovered = int((mouse[0] - 68) // 109) if 68 <= mouse[0] < 831 else -1
        self.canvas.fill(BACKGROUND)
        self.text("G A M E P L   /   L O C A L   P L A Y", 15, MINT, (450, 40))
        self.text("Connect Four", 50, TEXT, (450, 88))
        self.text("Find your line. Four discs. One good plan.", 18, MUTED, (450, 132))
        for x, mark, title, color in [(172, 1, "MINT", MINT), (366, 0, "DRAWS", MUTED), (560, -1, "CORAL", CORAL)]:
            pygame.draw.rect(self.canvas, PANEL, (x, 158, 168, 64), border_radius=14)
            self.text(title, 13, color, (x + 84, 176))
            self.text(str(self.scores[mark]), 24, TEXT, (x + 84, 202))
        pygame.draw.rect(self.canvas, (8, 12, 24), (68, 266, 764, 520), border_radius=24)
        pygame.draw.rect(self.canvas, (33, 48, 77), (68, 256, 764, 520), border_radius=24)
        if not finished(self.board) and not self.animation and hovered in legal_moves(self.board):
            pygame.draw.rect(self.canvas, (41, 61, 88), (70 + hovered * 109, 260, 106, 510), border_radius=18)
            pygame.draw.circle(self.canvas, MINT if self.turn == 1 else CORAL, (122 + hovered * 109, 237), 13)
        result = winner(self.board)
        line = next((line for line in WINNING_LINES if result and all(self.board[cell] == result for cell in line)), ())
        for cell, mark in enumerate(self.board):
            center = (122 + cell % 7 * 109, 300 + cell // 7 * 86)
            hidden = self.animation and self.animation[0] == cell
            color = BACKGROUND if not mark or hidden else MINT if mark == 1 else CORAL
            pygame.draw.circle(self.canvas, color, center, 35)
            if mark and not hidden:
                pygame.draw.circle(self.canvas, (255, 255, 255), center, 27, 1)
            if cell in line and not self.animation:
                pygame.draw.circle(self.canvas, TEXT, center, 40, 3)
        if self.animation:
            cell, mark, start = self.animation
            fraction = min(1., (pygame.time.get_ticks() - start) / 330)
            end_y = 300 + cell // 7 * 86
            y = 237 + (end_y - 237) * fraction * fraction
            pygame.draw.circle(self.canvas, MINT if mark == 1 else CORAL, (122 + cell % 7 * 109, round(y)), 35)
            if fraction >= 1:
                self.animation = None
        status = (f"{'Mint' if result == 1 else 'Coral'} wins. Beautifully connected!" if result else
                  "A full-board standoff. Another round?" if finished(self.board) else
                  f"{'Mint' if self.turn == 1 else 'Coral'}, choose your column.")
        self.text(status, 23, TEXT, (450, 810))
        self.text(f"ROUND {self.round:02}  /  Click a column or press 1–7  /  R: restart  /  Esc: quit", 13, MUTED, (450, 838))
        for name, rectangle in self.buttons.items():
            pygame.draw.rect(self.canvas, MINT if name == "round" else PANEL, rectangle, border_radius=10)
            if rectangle.collidepoint(mouse):
                pygame.draw.rect(self.canvas, TEXT, rectangle, 1, border_radius=10)
            self.text("New round" if name == "round" else "Reset scores", 16, BACKGROUND if name == "round" else MUTED, rectangle.center)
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
                            self.restart()
                        elif event.unicode in "1234567" and event.unicode:
                            self.drop(int(event.unicode) - 1)
                    elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        mouse = self.pointer()
                        if self.buttons["round"].collidepoint(mouse):
                            self.restart()
                        elif self.buttons["reset"].collidepoint(mouse):
                            self.restart(reset=True)
                        elif 68 <= mouse[0] < 831 and 226 <= mouse[1] < 776:
                            self.drop(int((mouse[0] - 68) // 109))
                self.clock.tick(60)
        finally:
            pygame.quit()


def play():
    ConnectFourWindow().run()
