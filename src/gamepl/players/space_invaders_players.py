"""Trajectory-informed controllers; learned inference has no action override."""

import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

from gamepl.games.space_invaders import (ALIEN_W, PLAYER_SPEED, SHIP_W, SHIP_Y, SHOT_SPEED,
    SPACING_X, WIDTH, aliens, front_aliens)

FEATURE_NAMES = ("player x", "fleet origin x", "fleet y", "fleet direction", "fleet speed", "alive fraction",
                 "nearest alien x", "lowest alien y", "predicted aim error", "left threat clearance",
                 "stay threat clearance", "right threat clearance", "nearest threat time", "nearest threat x error",
                 "cooldown fraction", "immune fraction", "remaining lives", "enemy shot speed")


def tactics(s, cfg):
    live = aliens(s, cfg)
    if not live:
        return 0., np.array([100., 100., 100.]), 100., 0., 0., 0.
    mincol, maxcol = min(i % cfg.cols for i, _, _ in live), max(i % cfg.cols for i, _, _ in live)
    low, high = ALIEN_W + 16 - mincol * SPACING_X, WIDTH - ALIEN_W - 16 - maxcol * SPACING_X
    span = high - low
    speed = cfg.fleet_speed * (1 + .8 * (1 - len(live) / (cfg.rows * cfg.cols)))
    targets = []
    for i, x, y in front_aliens(s, cfg):
        time = max(0., (SHIP_Y - 20 - y) / SHOT_SPEED)
        phase = (s.fleet_x - low + s.direction * speed * time) % (2 * span)
        future_origin = low + (phase if phase <= span else 2 * span - phase)
        aim = min(WIDTH - SHIP_W, max(SHIP_W, future_origin + (i % cfg.cols) * SPACING_X))
        targets.append((abs(aim - s.player), i, aim))
    _, _, aim = min(targets)
    clear = np.array([100., 100., 100.])
    nearest_time, nearest_error = 100., 0.
    for b in s.enemy_shots:
        time = (SHIP_Y - b.y) / b.vy if b.vy > 0 else 100.
        if 0 <= time <= 14:
            landing = b.x + b.vx * time
            if time < nearest_time:
                nearest_time, nearest_error = time, landing - s.player
            for j, direction in enumerate((-1, 0, 1)):
                position = min(WIDTH - SHIP_W, max(SHIP_W, s.player + direction * PLAYER_SPEED * time))
                clear[j] = min(clear[j], abs(landing - position) - SHIP_W - 7)
    nearest = min(live, key=lambda item: abs(item[1] - s.player))
    return aim - s.player, clear, nearest_time, nearest_error, nearest[1], max(y for _, _, y in live)


def features(s, cfg):
    aim, clear, time, danger_error, nearest, lowest = tactics(s, cfg)
    return np.array([s.player / WIDTH, s.fleet_x / WIDTH, s.fleet_y / 640, s.direction,
                     cfg.fleet_speed / 3, s.alive.bit_count() / (cfg.rows * cfg.cols), nearest / WIDTH, lowest / 640,
                     aim / WIDTH, *(np.clip(clear / 100, -1, 1)), min(time, 100) / 100, danger_error / WIDTH,
                     s.cooldown / 8, s.immune / 36, s.lives / 3, cfg.enemy_shot_speed / 10], dtype=np.float32)


def reference_action(s, cfg):
    aim, clear, *_ = tactics(s, cfg)
    desired = -1 if aim < -4 else 1 if aim > 4 else 0
    safe = [j for j in range(3) if clear[j] >= 0]
    if desired + 1 in safe:
        selected = desired
    elif safe:
        selected = min(safe, key=lambda j: (abs(aim - (j - 1) * PLAYER_SPEED), j)) - 1
    else:
        selected = int(clear.argmax()) - 1
    return (selected + 1) * 2 + 1  # Reference holds fire, not a learned firing strategy.


def reactive_action(s, cfg):
    live = front_aliens(s, cfg)
    if not live:
        return 3
    target = min(live, key=lambda item: abs(item[1] - s.player))[1]
    move = -1 if target - s.player < -4 else 1 if target - s.player > 4 else 0
    return (move + 1) * 2 + 1


class Network(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(18, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 6))

    def forward(self, x):
        return self.layers(x)


class NeuralPlayer:
    def __init__(self, network):
        self.network = network.eval()

    def __call__(self, state, cfg):
        with torch.no_grad():
            return int(self.network(torch.from_numpy(features(state, cfg))).argmax())

    @classmethod
    def load(cls, path):
        saved = torch.load(path, map_location="cpu", weights_only=True)
        if saved["architecture"] != "space_invaders_18_64_64_6_v1":
            raise ValueError("Unknown Space Invaders model.")
        net = Network()
        net.load_state_dict(saved["state_dict"])
        return cls(net)


def leaf(tree, row):
    while "feature" in tree:
        tree = tree["left"] if row[tree["feature"]] <= tree["threshold"] else tree["right"]
    return np.asarray(tree["value"])


def tree_batch(tree, x):
    result = np.zeros((len(x), 6))
    def visit(node, rows):
        if not len(rows):
            return
        if "feature" not in node:
            result[rows] = node["value"]
        else:
            left = x[rows, node["feature"]] <= node["threshold"]
            visit(node["left"], rows[left])
            visit(node["right"], rows[~left])
    visit(tree, np.arange(len(x)))
    return result


def program_scores(program, x):
    used = x[:, :8] if program["input"] == "kinematic" else x
    return program["rate"] * sum(tree_batch(tree, used) for tree in program["trees"])


class ProgramPlayer:
    def __init__(self, program):
        if program.get("language_version") != 1 or program.get("game") != "space_invaders":
            raise ValueError("Unsupported shooter program.")
        self.program = program

    def __call__(self, state, cfg):
        row = features(state, cfg)
        if self.program["input"] == "kinematic":
            row = row[:8]
        return int((self.program["rate"] * sum(leaf(t, row) for t in self.program["trees"])).argmax())

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text()))


def nodes(tree):
    return 1 if "feature" not in tree else 1 + nodes(tree["left"]) + nodes(tree["right"])


def program_text(program):
    lines = [program["method"], "", "Joint actions: left, left+fire, stay, stay+fire, right, right+fire.",
             "Sum all vector leaf scores, multiply by rate, choose largest; lowest action index breaks ties.",
             f"rate = {program['rate']}. No reference-action override or search fallback is applied.",
             "Trajectory/clearance features are hand-designed; their computation is excluded from node counts.",
             "The supervised reference holds fire; these programs do not learn strategic fire timing.", ""]
    def render(tree, indent):
        if "feature" not in tree:
            lines.append(indent + f"return {tree['value']}")
            return
        lines.append(indent + f"IF {FEATURE_NAMES[tree['feature']]} <= {tree['threshold']:.17g}:")
        render(tree["left"], indent + "  ")
        lines.append(indent + "ELSE:")
        render(tree["right"], indent + "  ")
    for i, tree in enumerate(program["trees"], 1):
        lines.append(f"Tree {i}")
        render(tree, "  ")
    return "\n".join(lines) + "\n"
