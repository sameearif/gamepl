"""Headless UI validation including scoring and the trained controller."""

from dataclasses import replace
import sys

import pygame

from gamepl.ui.pong_window import PongWindow


def main():
    ui = PongWindow(checkpoint=sys.argv[2] if len(sys.argv) > 2 else None)
    ui.draw()
    assert ui.paused
    ui.toggle_pause()
    for _ in range(90):
        ui.advance(0)
    ui.draw()
    pygame.image.save(ui.canvas, sys.argv[1])
    ui.state = replace(ui.state, point=1)
    ui.advance(0)
    assert ui.scores[0] >= 1
    ui.scores, ui.paused = [6, 0], False
    ui.state = replace(ui.state, point=1)
    ui.advance(0)
    assert ui.scores == [7, 0] and ui.paused
    ui.reset()
    assert ui.scores == [0, 0] and ui.paused
    ui.window = pygame.display.set_mode((480, 640), pygame.RESIZABLE)
    ui.draw()
    pygame.event.post(pygame.event.Event(pygame.QUIT))
    ui.run()
    print(f"Pong UI passed: {ui.ai_name} AI, drawing, motion, scoring, match end, pause, reset, resize and quit.")


if __name__ == "__main__":
    main()
