"""Learned and reference controllers in a canonical left-paddle view."""

import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

from gamepl.games.pong import HEIGHT, PADDLE_HALF, intercept, reference_action, target

FEATURE_NAMES = ("ball x", "ball y", "ball vx", "ball vy", "own paddle y", "rival paddle y",
                 "reflected intercept y", "target minus paddle y", "approaching", "time to intercept")


def features(state):
    landing, time = intercept(state)
    return np.array([state.x, state.y / HEIGHT, state.vx / 1.5, state.vy / 1.5,
                     state.left / HEIGHT, state.right / HEIGHT, landing / HEIGHT,
                     (target(state) - state.left) / HEIGHT, state.vx < 0, min(time, 3.) / 3], dtype=np.float32)


class PongNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(10, 64), nn.ReLU(), nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 3))

    def forward(self, x):
        return self.layers(x)


class NeuralPlayer:
    def __init__(self, network):
        self.network = network.eval()

    def __call__(self, state):
        with torch.no_grad():
            return int(self.network(torch.from_numpy(features(state))).argmax()) - 1

    @classmethod
    def load(cls, path):
        saved = torch.load(path, map_location="cpu", weights_only=True)
        if saved["architecture"] != "pong_10_64_64_3_v1":
            raise ValueError("Unknown Pong model.")
        net = PongNetwork()
        net.load_state_dict(saved["state_dict"])
        return cls(net)


def tree_value(tree, row):
    while "feature" in tree:
        tree = tree["left"] if row[tree["feature"]] <= tree["threshold"] else tree["right"]
    return np.asarray(tree["value"])


def tree_batch(tree, x):
    result = np.zeros((len(x), 3))
    def visit(node, indices):
        if not len(indices):
            return
        if "feature" not in node:
            result[indices] = node["value"]
        else:
            left = x[indices, node["feature"]] <= node["threshold"]
            visit(node["left"], indices[left])
            visit(node["right"], indices[~left])
    visit(tree, np.arange(len(x)))
    return result


def program_scores(program, x):
    inputs = x[:, :6] if program["input"] == "kinematic" else x
    return sum(tree_batch(tree, inputs) for tree in program["trees"]) * program["rate"]


class ProgramPlayer:
    def __init__(self, program):
        if program.get("language_version") != 1 or program.get("game") != "pong":
            raise ValueError("Unsupported Pong program.")
        self.program = program

    def __call__(self, state):
        x = features(state)
        if self.program["input"] == "kinematic":
            x = x[:6]
        scores = sum(tree_value(t, x) for t in self.program["trees"]) * self.program["rate"]
        return int(scores.argmax()) - 1

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text()))


def reactive_action(state):
    error = state.y - state.left
    return -1 if error < -.009 else 1 if error > .009 else 0


def nodes(tree):
    return 1 if "feature" not in tree else 1 + nodes(tree["left"]) + nodes(tree["right"])


def program_text(program):
    lines = [program["method"], "", "Each leaf returns preferences for up, stay, down. The first action breaks ties.",
             f"Sum all tree preferences and multiply by {program['rate']}; choose the largest.",
             "Features are normalized; trajectory reflection and clamped target are hand-designed, not learned.",
             "The trajectory helper supplies features only, with no reference-action or search override.",
             "Node counts exclude physics, feature code and summation.", ""]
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
