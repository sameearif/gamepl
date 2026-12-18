"""Budgeted graph search using learned state values, never reference distances.

The queue uses g + h. Each state is expanded once; learned h is not admissible,
so found paths need not be shortest. Search is complete if the finite graph fits
the expansion budget. The zero-heuristic control is uniform-cost search.
"""

from dataclasses import dataclass
import heapq
from itertools import count
import json
from pathlib import Path

import numpy as np
import torch
from torch import nn

from gamepl.games.sokoban import solved, step
from gamepl.players.sokoban_program import batch_tree
from gamepl.research.sokoban.features import board_features, summary

STATE_FEATURES = ("boxes on goals", "minimum assignment wall distance", "minimum assignment Manhattan distance",
                  "player to nearest box wall distance", "reachable push positions", "nearest push position distance",
                  "boxes on static dead squares", "legal actions", "player on goal", "box adjacencies",
                  "box-wall adjacencies", "reachable floor fraction")
SCALES = np.array([2, 36, 36, 36, 8, 36, 2, 4, 1, 8, 8, 1], dtype=np.float32)


def state_features(level, state):
    return np.asarray(summary(level, state), dtype=np.float32) / SCALES


class BoardValueNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(144, 128), nn.ReLU(), nn.Linear(128, 128),
                                    nn.ReLU(), nn.Linear(128, 1), nn.Softplus())

    def forward(self, x):
        return self.layers(x).squeeze(-1)


class NeuralHeuristic:
    def __init__(self, network):
        self.network = network.eval()

    def __call__(self, level, states):
        x = np.asarray([board_features(level, s) for s in states])
        with torch.no_grad():
            return self.network(torch.from_numpy(x)).numpy() * 32

    @classmethod
    def load(cls, path):
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        if checkpoint["architecture"] != "sokoban_board_value_144_128_128_v1":
            raise ValueError("Unknown board-value network.")
        network = BoardValueNetwork()
        network.load_state_dict(checkpoint["state_dict"])
        return cls(network)


def program_values(program, x):
    return program["rate"] * sum(batch_tree(t, x) for t in program["trees"])


class ProgramHeuristic:
    def __init__(self, program):
        if program.get("language_version") != 2 or program.get("game") != "sokoban_value":
            raise ValueError("Unsupported Sokoban heuristic program.")
        if program["input"] not in ("board", "geometry"):
            raise ValueError("Unknown value feature representation.")
        self.program = program

    def __call__(self, level, states):
        feature_fn = board_features if self.program["input"] == "board" else state_features
        return program_values(self.program, np.asarray([feature_fn(level, s) for s in states])) * 32

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text()))


@dataclass
class PlanResult:
    outcome: str
    actions: list[int]
    expanded: int
    scored: int


def plan(level, initial, heuristic, budget=2000):
    """Return a whole executable plan; caches are local to this one search."""
    if budget < 1:
        raise ValueError("Search budget must be positive.")
    level.validate(initial)
    serial, expanded = count(), 0
    estimates = {}

    def score(states):
        missing = [s for s in states if s not in estimates]
        if missing:
            values = np.asarray(heuristic(level, missing), dtype=float)
            if values.shape != (len(missing),) or not np.isfinite(values).all():
                raise ValueError("Heuristic returned invalid values.")
            estimates.update(zip(missing, np.clip(values, 0, 64)))

    score([initial])
    queue = [(float(estimates[initial]), 0, next(serial), initial)]
    closed, costs, parents = set(), {initial: 0}, {}
    while queue:
        _, g, _, state = heapq.heappop(queue)
        if state in closed or g != costs[state]:
            continue
        if solved(level, state):
            actions = []
            while state != initial:
                state, action = parents[state]
                actions.append(action)
            return PlanResult("solved", list(reversed(actions)), expanded, len(estimates))
        if expanded >= budget:
            return PlanResult("budget", [], expanded, len(estimates))
        closed.add(state)
        expanded += 1
        successors = [(a, following) for a in range(4)
                      if (following := step(level, state, a)) is not None and following not in closed
                      and g + 1 < costs.get(following, float("inf"))]
        score([s for _, s in successors])
        for action, following in successors:
            costs[following] = g + 1
            parents[following] = state, action
            heapq.heappush(queue, (g + 1 + float(estimates[following]), g + 1, next(serial), following))
    return PlanResult("exhausted", [], expanded, len(estimates))


def zero_heuristic(level, states):
    return np.zeros(len(states))


def heuristic_text(program):
    lines = [program["method"], "", "This is a state-value heuristic used by the following planner:",
             "1. Start a priority queue with the initial state, g=0, priority=g+h.",
             "2. Pop the least priority, then g, then insertion-order entry.",
             "3. Discard already-expanded states and outdated g entries.",
             "4. If all boxes are on goals, reconstruct and return the whole action path.",
             "5. Fail explicitly if the expansion budget has been reached.",
             "6. Expand once; generate legal U,R,D,L successors and keep improving g paths.",
             "7. Set h = clip(32 * value(state), 0, 64), and push with priority=g+h.",
             "8. Repeat. Empty queue means no solution. No oracle or fallback is used.",
             "The default budget is 2000 expansions; learned heuristics are not guaranteed admissible.",
             "value(state) = rate * sum(tree leaves). Static feature code and this search are outside tree-node counts.",
             f"rate = {program['rate']}", ""]

    def render(tree, indent):
        if "feature" not in tree:
            lines.append(indent + f"return {tree['value']:.17g}")
            return
        i = tree["feature"]
        name = STATE_FEATURES[i] if program["input"] == "geometry" else f"cell {i // 4} {('wall', 'goal', 'box', 'player')[i % 4]}"
        lines.append(indent + f"IF {name} <= {tree['threshold']:.17g}:")
        render(tree["left"], indent + "  ")
        lines.append(indent + "ELSE:")
        render(tree["right"], indent + "  ")
    for i, tree in enumerate(program["trees"], 1):
        lines.append(f"Tree {i}")
        render(tree, "  ")
    return "\n".join(lines) + "\n"
