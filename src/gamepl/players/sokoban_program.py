"""Portable finite decision-tree language for Sokoban policies (no sklearn)."""

import json
from pathlib import Path

import numpy as np

from gamepl.games.sokoban import legal_moves
from gamepl.research.sokoban.features import FEATURE_NAMES, board_features, move_features


def node_count(tree):
    return 1 if "feature" not in tree else 1 + node_count(tree["left"]) + node_count(tree["right"])


def tree_value(tree, features):
    while "feature" in tree:
        tree = tree["left"] if features[tree["feature"]] <= tree["threshold"] else tree["right"]
    return tree["value"]


def batch_tree(tree, features):
    """Vector interpreter; exact threshold semantics match the scalar interpreter."""
    shape = features.shape[:-1]
    flat = features.reshape(-1, features.shape[-1])
    leaf = tree
    while "feature" in leaf:
        leaf = leaf["left"]
    result = np.zeros((len(flat),) + np.asarray(leaf["value"]).shape)

    def visit(node, indices):
        if not len(indices):
            return
        if "feature" not in node:
            result[indices] = node["value"]
        else:
            left = flat[indices, node["feature"]] <= node["threshold"]
            visit(node["left"], indices[left])
            visit(node["right"], indices[~left])
    visit(tree, np.arange(len(flat)))
    return result.reshape(shape + result.shape[1:])


def batch_scores(program, features, boards):
    if program["kind"] == "board_tree":
        return batch_tree(program["trees"][0], boards)
    return program["rate"] * sum(batch_tree(tree, features) for tree in program["trees"])


class ProgramPlayer:
    def __init__(self, program):
        if program.get("language_version") != 1 or program.get("game") != "sokoban":
            raise ValueError("Unsupported Sokoban program.")
        if program["kind"] not in ("board_tree", "move_scores"):
            raise ValueError("Unsupported policy kind.")
        self.program = program

    def scores(self, level, state):
        p = self.program
        if p["kind"] == "board_tree":
            return np.asarray(tree_value(p["trees"][0], board_features(level, state)))
        features, _ = move_features(level, state)
        return np.asarray([p["rate"] * sum(tree_value(t, f) for t in p["trees"]) for f in features])

    def __call__(self, level, state):
        legal = legal_moves(level, state)
        if not legal:
            raise ValueError("No legal actions.")
        scores = self.scores(level, state)
        return max(legal, key=lambda a: scores[a])

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text()))


def program_text(program):
    lines = [program["method"], "", "Only legal U,R,D,L actions are candidates; that order breaks ties.",
             "Board trees return four action preferences; score trees are summed for each candidate.",
             f"Score multiplier: {program['rate']}. Feature calculations are excluded from node counts.",
             "Features use normalized fractions; exact definitions are in features.py and docs/sokoban_features.md.", ""]

    def render(tree, indent):
        if "feature" not in tree:
            lines.append(indent + f"return {tree['value']}")
            return
        i = tree["feature"]
        name = FEATURE_NAMES[i] if program["kind"] == "move_scores" else f"cell {i // 4} {('wall', 'goal', 'box', 'player')[i % 4]}"
        lines.append(indent + f"IF {name} <= {tree['threshold']:.17g}:")
        render(tree["left"], indent + "  ")
        lines.append(indent + "ELSE:")
        render(tree["right"], indent + "  ")

    for i, tree in enumerate(program["trees"], 1):
        lines.append(f"Tree {i}")
        render(tree, "  ")
    return "\n".join(lines) + "\n"
