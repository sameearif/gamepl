"""Endgame window interaction, rule, rendering and trained-model smoke checks."""

import sys
import pygame

from gamepl.games.chess import Move, terminal
from gamepl.ui.chess_window import ChessWindow


def main():
    ui = ChessWindow(tablebase=sys.argv[2], checkpoint=sys.argv[3] if len(sys.argv) > 3 else None)
    ui.draw()
    ui.click_square(ui.state.rook)
    assert ui.selected == ui.state.rook
    ui.activate("hint")
    assert ui.hint in ui.table.optimal_moves(ui.state)
    initial = ui.state
    ui.make_move(ui.hint)
    ui.tick_ai(ui.last_tick + 500)
    assert len(ui.moves) == 2
    ui.activate("undo")
    assert ui.state == initial
    ui.index = 3
    ui.load()
    ui.make_move(Move("R", 63))
    assert terminal(ui.state) == "checkmate"
    ui.activate("reset")
    ui.activate("next")
    assert ui.index == 0
    if ui.model:
        ui.activate("mode")
        ui.activate("mode")
        assert ui.mode == "certified"
        ui.tick_ai(ui.last_tick + 500)
        assert len(ui.moves) == 1
    ui.activate("reset")
    ui.mode = "human"
    ui.draw()
    pygame.image.save(ui.canvas, sys.argv[1])
    ui.window = pygame.display.set_mode((480, 640), pygame.RESIZABLE)
    ui.draw()
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    ui.run()
    print(f"Chess UI passed: selection, exact hint/defence, undo, checkmate, reset, next, "
          f"{'trained certified mode' if ui.model else 'exact-only mode'}, draw, resize and quit.")


if __name__ == "__main__":
    main()
