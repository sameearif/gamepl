"""Finite tree policies with seven column actions and readable text exports."""

from gamepl.games.connect_four import legal_moves
from gamepl.research.connect_four.features import FEATURE_NAMES, move_features
from gamepl.research.output_files import read_json


def leaf(tree, features):
    while "feature" in tree:
        tree = tree["left"] if features[tree["feature"]] <= tree["threshold"] else tree["right"]
    return tree


def node_count(tree):
    return 1 if "feature" not in tree else 1 + node_count(tree["left"]) + node_count(tree["right"])


class ProgramPlayer:
    def __init__(self, program):
        self.program = program

    def scores(self, board):
        if self.program["kind"] == "board_tree":
            return leaf(self.program["trees"][0], board)["preferences"]
        scores = [float("-inf")] * 7
        for column in legal_moves(board):
            features = move_features(board, column)
            scores[column] = self.program["rate"] * sum(leaf(tree, features)["score"]
                                                        for tree in self.program["trees"])
        return scores

    def raw_action(self, board):
        if self.program["kind"] != "board_tree":
            raise ValueError("Scoring programs operate on legal columns only.")
        scores = self.scores(board)
        return max(range(7), key=lambda column: scores[column])

    def __call__(self, board):
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No legal columns remain.")
        scores = self.scores(board)
        return max(moves, key=lambda column: scores[column])

    @classmethod
    def load(cls, path):
        return cls(read_json(path))


def program_text(program):
    lines = [program["name"], "", "Columns are numbered 1-7 from left to right.",
             "Only non-full columns compete. Lowest column number breaks score ties.",
             f"Final score = {program['rate']} x sum of tree scores (or column preferences for a board tree).", ""]

    def render(tree, indent):
        if "feature" in tree:
            feature = tree["feature"]
            name = (f"Mark at row {feature // 7 + 1}, column {feature % 7 + 1} (-1 rival, 0 empty, +1 us)"
                    if program["kind"] == "board_tree" else FEATURE_NAMES[feature])
            lines.append(f"{indent}IF {name} <= {tree['threshold']:g}:")
            render(tree["left"], indent + "    ")
            lines.append(indent + "ELSE:")
            render(tree["right"], indent + "    ")
        elif "score" in tree:
            lines.append(f"{indent}score = {tree['score']:.6f}")
        else:
            lines.append(indent + ", ".join(f"column {index + 1}: {score:.6f}" for index, score in enumerate(tree["preferences"])))

    for index, tree in enumerate(program["trees"], 1):
        lines.append(f"Tree {index}")
        render(tree, "    ")
    return "\n".join(lines) + "\n"
