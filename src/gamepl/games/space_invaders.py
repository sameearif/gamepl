"""Original deterministic single-wave shooter, fixed at 30 control ticks/second.

Joint actions: 0 left, 1 left+fire, 2 stay, 3 stay+fire, 4 right, 5 right+fire.
RNG is counter-based from scenario seed/tick. No global random state is used.
"""

from dataclasses import dataclass, replace
import math
import random

WIDTH, HEIGHT, SHIP_Y = 480., 640., 584.
SHIP_W, SHIP_H, ALIEN_W, ALIEN_H = 16., 10., 16., 11.
SPACING_X, SPACING_Y, DROP = 56., 38., 12.
PLAYER_SPEED, SHOT_SPEED, COOLDOWN, IMMUNITY = 7.5, 14., 8, 36


@dataclass(frozen=True)
class Config:
    rows: int = 3
    cols: int = 6
    fleet_speed: float = 1.2
    fire_interval: int = 60
    enemy_shot_speed: float = 5.
    horizon: int = 1200
    lives: int = 3

    def __post_init__(self):
        if not (1 <= self.rows <= 3 and 1 <= self.cols <= 6 and .1 <= self.fleet_speed <= 4
                and self.fire_interval >= 8 and 1 <= self.enemy_shot_speed <= 12
                and self.horizon > 0 and self.lives > 0):
            raise ValueError("Unsupported Space Invaders configuration.")


@dataclass(frozen=True)
class Bullet:
    x: float
    y: float
    vx: float
    vy: float


@dataclass(frozen=True)
class State:
    player: float
    fleet_x: float
    fleet_y: float
    direction: int
    alive: int
    seed: int
    tick: int = 0
    lives: int = 3
    cooldown: int = 0
    immune: int = 0
    shots: tuple[Bullet, ...] = ()
    enemy_shots: tuple[Bullet, ...] = ()
    score: int = 0
    outcome: str = "live"


def initial(seed, config=Config()):
    rng = random.Random(seed)
    return State(rng.uniform(60, WIDTH - 60), WIDTH / 2 - (config.cols - 1) * SPACING_X / 2 + rng.uniform(-20, 20),
                 rng.uniform(65, 100), rng.choice((-1, 1)), (1 << (config.rows * config.cols)) - 1,
                 seed, lives=config.lives)


def aliens(s, cfg):
    return [(i, s.fleet_x + (i % cfg.cols) * SPACING_X, s.fleet_y + (i // cfg.cols) * SPACING_Y)
            for i in range(cfg.rows * cfg.cols) if s.alive & (1 << i)]


def front_aliens(s, cfg):
    result = {}
    for item in aliens(s, cfg):
        result[item[0] % cfg.cols] = item
    return list(result.values())


def fleet_motion(s, cfg):
    live = aliens(s, cfg)
    if not live:
        return s.fleet_x, s.fleet_y, s.direction
    speed = cfg.fleet_speed * (1 + .8 * (1 - s.alive.bit_count() / (cfg.rows * cfg.cols)))
    proposed = s.fleet_x + s.direction * speed
    mincol, maxcol = min(i % cfg.cols for i, _, _ in live), max(i % cfg.cols for i, _, _ in live)
    lower = ALIEN_W + 16 - mincol * SPACING_X
    upper = WIDTH - ALIEN_W - 16 - maxcol * SPACING_X
    if proposed < lower or proposed > upper:
        return min(upper, max(lower, proposed)), s.fleet_y + DROP, -s.direction
    return proposed, s.fleet_y, s.direction


def segment_hit(x0, y0, x1, y1, half_w, half_h):
    """Time of segment entry into an axis-aligned rectangle centered at zero."""
    lo, hi = 0., 1.
    for p, delta, half in ((x0, x1 - x0, half_w), (y0, y1 - y0, half_h)):
        if abs(delta) < 1e-12:
            if abs(p) > half:
                return None
        else:
            a, b = (-half - p) / delta, (half - p) / delta
            lo, hi = max(lo, min(a, b)), min(hi, max(a, b))
            if lo > hi:
                return None
    return lo


def step(s, action, cfg=Config()):
    if action not in range(6):
        raise ValueError("Space Invaders joint action must be 0..5.")
    if s.outcome != "live":
        return s
    if not (0 <= s.alive < 1 << (cfg.rows * cfg.cols)) or s.direction not in (-1, 1):
        raise ValueError("Invalid fleet state.")
    if not all(math.isfinite(v) for v in (s.player, s.fleet_x, s.fleet_y)):
        raise ValueError("Nonfinite shooter state.")
    if not all(math.isfinite(v) for b in s.shots + s.enemy_shots for v in (b.x, b.y, b.vx, b.vy)):
        raise ValueError("Nonfinite projectile state.")
    move, fire = action // 2 - 1, bool(action % 2)
    player = min(WIDTH - SHIP_W, max(SHIP_W, s.player + move * PLAYER_SPEED))
    fx, fy, direction = fleet_motion(s, cfg)
    dx, dy = fx - s.fleet_x, fy - s.fleet_y
    cooldown, immune = max(0, s.cooldown - 1), max(0, s.immune - 1)
    own = list(s.shots)
    if fire and cooldown == 0:
        own.append(Bullet(player, SHIP_Y - SHIP_H - 6, 0., -SHOT_SPEED))
        cooldown = COOLDOWN
    incoming = list(s.enemy_shots)
    if s.tick % cfg.fire_interval == cfg.fire_interval // 2:
        rng = random.Random((s.seed << 32) ^ (s.tick * 2654435761))
        front = front_aliens(s, cfg)
        if front:
            _, x, y = rng.choice(front)
            incoming.append(Bullet(x + dx, y + dy + ALIEN_H + 6, rng.uniform(-1.3, 1.3), cfg.enemy_shot_speed))
    alive, score, next_own = s.alive, s.score, []
    for bullet in own:
        endx, endy = bullet.x + bullet.vx, bullet.y + bullet.vy
        candidates = []
        for i, x, y in aliens(s, cfg):
            if alive & (1 << i):
                time = segment_hit(bullet.x - x, bullet.y - y, endx - (x + dx), endy - (y + dy), ALIEN_W + 2, ALIEN_H + 5)
                if time is not None:
                    candidates.append((time, i))
        if candidates:
            _, i = min(candidates)
            alive &= ~(1 << i)
            score += 10
        elif endy >= -10 and -10 <= endx <= WIDTH + 10:
            next_own.append(Bullet(endx, endy, bullet.vx, bullet.vy))
    lives, next_enemy = s.lives, []
    for bullet in incoming:
        endx, endy = bullet.x + bullet.vx, bullet.y + bullet.vy
        contact = segment_hit(bullet.x - s.player, bullet.y - SHIP_Y, endx - player, endy - SHIP_Y, SHIP_W + 3, SHIP_H + 6)
        if contact is not None:
            if immune == 0:
                lives -= 1
                immune = IMMUNITY
        elif endy <= HEIGHT + 12 and -12 <= endx <= WIDTH + 12:
            next_enemy.append(Bullet(endx, endy, bullet.vx, bullet.vy))
    next_state = State(player, fx, fy, direction, alive, s.seed, s.tick + 1, lives, cooldown, immune,
                       tuple(next_own), tuple(next_enemy), score)
    # Explicit simultaneous-event precedence: losing the last life precedes clearing.
    if lives <= 0:
        return replace(next_state, outcome="destroyed")
    if not alive:
        return replace(next_state, outcome="cleared")
    if max(y + ALIEN_H for _, _, y in aliens(next_state, cfg)) >= SHIP_Y - SHIP_H:
        return replace(next_state, outcome="invaded")
    if next_state.tick >= cfg.horizon:
        return replace(next_state, outcome="timeout")
    return next_state
