"""Execute graphical smoke checks without a physical display."""

import sys

import pygame

from gamepl.games.sokoban import solved
from gamepl.research.sokoban.solver import solution
from gamepl.ui.sokoban_window import LEVELS, SokobanWindow


def main():
    ui = SokobanWindow()
    for index in range(len(LEVELS)):
        ui.index = index
        ui.load()
        initial = ui.state
        path = solution(ui.level, initial)
        assert path and len(path) > 0
        ui.activate("hint")
        assert "Hint" in ui.message
        for action in path:
            ui.move(action)
        assert solved(ui.level, ui.state)
        ui.activate("undo")
        assert not solved(ui.level, ui.state)
        ui.activate("reset")
        assert ui.state == initial and ui.moves == ui.pushes == 0
    ui.index = 0
    ui.load()
    ui.draw()
    pygame.image.save(ui.canvas, sys.argv[1])
    ui.window = pygame.display.set_mode((480, 640), pygame.RESIZABLE)
    ui.draw()
    ui.activate("next")
    assert ui.index == 1
    ui.activate("previous")
    assert ui.index == 0
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    ui.run()
    print("UI passed: all curated levels solved, hint, undo, reset, next/previous, draw, resize, quit.")


if __name__ == "__main__":
    main()
