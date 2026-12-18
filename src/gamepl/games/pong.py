"""Original, fixed-control-step Pong with event-based ball collision times.

Paddles move first, then remain fixed during the ball integration interval.
Actions are -1 up, 0 stay, +1 down. All distances use a unit-width arena.
"""

from dataclasses import dataclass, replace
import math
import random

WIDTH, HEIGHT = 1., .625
BALL_RADIUS, PADDLE_X, PADDLE_WIDTH = .01, .05, .014
PADDLE_HALF, PADDLE_SPEED, DT = .07, .85, 1 / 60
LEFT_PLANE = PADDLE_X + PADDLE_WIDTH / 2 + BALL_RADIUS
RIGHT_PLANE = 1 - LEFT_PLANE


@dataclass(frozen=True)
class State:
    x: float
    y: float
    vx: float
    vy: float
    left: float = HEIGHT / 2
    right: float = HEIGHT / 2
    left_hits: int = 0
    right_hits: int = 0
    point: int = 0  # +1 left scores; -1 right scores; 0 live.


def serve(seed, speed=.75, direction=None):
    rng = random.Random(seed)
    angle = rng.uniform(-.75, .75)
    direction = rng.choice((-1, 1)) if direction is None else direction
    if direction not in (-1, 1) or speed <= 0:
        raise ValueError("Invalid serve speed or direction.")
    return State(.5, rng.uniform(.18, HEIGHT - .18), direction * speed * math.cos(angle), speed * math.sin(angle))


def mirror(state):
    """View the right paddle as the left paddle; vertical action signs stay fixed."""
    return State(1 - state.x, state.y, -state.vx, state.vy, state.right, state.left,
                 state.right_hits, state.left_hits, -state.point)


def reflected_y(y):
    span = HEIGHT - 2 * BALL_RADIUS
    phase = (y - BALL_RADIUS) % (2 * span)
    return BALL_RADIUS + (phase if phase <= span else 2 * span - phase)


def intercept(state):
    """Geometric intercept before the next paddle hit; ignores the other paddle."""
    if state.vx >= -1e-9 or state.x < LEFT_PLANE:
        return HEIGHT / 2, 0.
    time = (LEFT_PLANE - state.x) / state.vx
    return reflected_y(state.y + state.vy * time), time


def target(state):
    y, _ = intercept(state)
    return min(HEIGHT - PADDLE_HALF, max(PADDLE_HALF, y))


def reference_action(state):
    error = target(state) - state.left
    return -1 if error < -.009 else 1 if error > .009 else 0


def step(state, left_action, right_action, dt=DT, paddle_speed=PADDLE_SPEED, paddle_half=PADDLE_HALF):
    if left_action not in (-1, 0, 1) or right_action not in (-1, 0, 1):
        raise ValueError("Pong actions must be -1, 0, +1.")
    if not 0 < dt <= .1 or paddle_half <= BALL_RADIUS or paddle_half >= HEIGHT / 2 or paddle_speed <= 0:
        raise ValueError("Invalid integration interval or paddle configuration.")
    if not all(math.isfinite(v) for v in (state.x, state.y, state.vx, state.vy, state.left, state.right)):
        raise ValueError("Nonfinite Pong state.")
    if state.point:
        return state
    if not (-BALL_RADIUS - 1e-9 <= state.x <= 1 + BALL_RADIUS + 1e-9
            and BALL_RADIUS - 1e-9 <= state.y <= HEIGHT - BALL_RADIUS + 1e-9):
        raise ValueError("Live ball is outside the arena.")
    left = min(HEIGHT - paddle_half, max(paddle_half, state.left + left_action * paddle_speed * dt))
    right = min(HEIGHT - paddle_half, max(paddle_half, state.right + right_action * paddle_speed * dt))
    x, y, vx, vy = state.x, state.y, state.vx, state.vy
    lh, rh, remaining = state.left_hits, state.right_hits, dt
    for _ in range(32):
        events = []
        if vy < -1e-12:
            events.append(((BALL_RADIUS - y) / vy, "wall"))
        elif vy > 1e-12:
            events.append(((HEIGHT - BALL_RADIUS - y) / vy, "wall"))
        if vx < -1e-12:
            events.append(((-BALL_RADIUS - x) / vx, "right_scores"))
            if x >= LEFT_PLANE - 1e-12:
                events.append(((LEFT_PLANE - x) / vx, "left_paddle"))
        elif vx > 1e-12:
            events.append(((1 + BALL_RADIUS - x) / vx, "left_scores"))
            if x <= RIGHT_PLANE + 1e-12:
                events.append(((RIGHT_PLANE - x) / vx, "right_paddle"))
        events = [(max(0., t), kind) for t, kind in events if t >= -1e-10 and t <= remaining + 1e-12]
        if not events:
            x, y = x + vx * remaining, y + vy * remaining
            remaining = 0.
            break
        time, kind = min(events, key=lambda item: item[0])
        x, y, remaining = x + vx * time, y + vy * time, max(0., remaining - time)
        if kind == "wall":
            y = min(HEIGHT - BALL_RADIUS, max(BALL_RADIUS, y))
            vy = -vy
        elif kind.endswith("scores"):
            return State(x, y, vx, vy, left, right, lh, rh, 1 if kind == "left_scores" else -1)
        else:
            is_left = kind == "left_paddle"
            center = left if is_left else right
            if abs(y - center) <= paddle_half + BALL_RADIUS:
                offset = max(-1., min(1., (y - center) / paddle_half))
                angle = offset * 1.05
                speed = min(1.25, math.hypot(vx, vy) * 1.035)
                vx = (1 if is_left else -1) * speed * math.cos(angle)
                vy = speed * math.sin(angle)
                lh, rh = lh + is_left, rh + (not is_left)
            else:
                # Advance past a missed plane so its zero-time event cannot repeat.
                epsilon = min(1e-9, remaining)
                x, y, remaining = x + vx * epsilon, y + vy * epsilon, remaining - epsilon
                if epsilon == 0:
                    x += math.copysign(1e-12, vx)
        if remaining <= 1e-12:
            break
    else:
        raise ValueError("Too many collision events in one control step.")
    return State(x, y, vx, vy, left, right, lh, rh)
