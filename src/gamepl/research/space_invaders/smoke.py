"""Headless graphical checks, real wave clear and the actual trained pilot."""

from dataclasses import replace
import sys
import pygame

from gamepl.ui.space_invaders_window import SpaceInvadersWindow


def main():
    ui = SpaceInvadersWindow(checkpoint=sys.argv[2] if len(sys.argv) > 2 else None)
    ui.draw()
    assert ui.paused
    ui.activate("pause")
    ui.mode = 1 if ui.learned else ui.modes.index("Reference pilot")
    for _ in range(120):
        ui.advance()
    ui.draw()
    pygame.image.save(ui.canvas, sys.argv[1])
    for _ in range(1200):
        if ui.state.outcome != "live":
            break
        ui.advance()
    assert ui.state.outcome == "cleared"
    old_score = ui.state.score
    ui.activate("next")
    assert ui.wave == 2 and ui.paused and ui.total_score == old_score
    ui.activate("reset")
    assert ui.wave == 1 and ui.total_score == 0 and ui.paused
    ui.state = replace(ui.state, lives=0, outcome="destroyed")
    ui.draw()
    ui.activate("reset")
    ui.activate("mode")
    ui.window = pygame.display.set_mode((480, 640), pygame.RESIZABLE)
    ui.draw()
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    ui.run()
    print(f"Shooter UI passed: {'trained' if ui.learned else 'reference'} pilot, wave clear, "
          "score, lives/game over, next wave, pause, reset, mode switch, resize and quit.")


if __name__ == "__main__":
    main()
