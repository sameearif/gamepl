"""Execute and display the finite tree policy language without scikit-learn."""

from gamepl.games.tic_tac_toe import CELL_NAMES, legal_moves
from gamepl.research.features import board_features, feature_names, move_features
from gamepl.research.output_files import read_json


def tree_result(tree, features):
    while "feature" in tree:
        tree = tree["left"] if features[tree["feature"]] <= tree["threshold"] else tree["right"]
    return tree


class ProgramPlayer:
    def __init__(self, program):
        if program["kind"] not in ("board_decision_tree", "move_scoring_program"):
            raise ValueError("Unknown readable-policy kind.")
        self.program = program

    def scores(self, board):
        board = tuple(board)
        mode = self.program["features"]
        if self.program["kind"] == "board_decision_tree":
            features = board_features(board, mode)
            return tree_result(self.program["trees"][0], features)["move_preferences"]
        result = [float("-inf")] * 9
        for move in legal_moves(board):
            features = move_features(board, move, mode)
            result[move] = self.program["learning_rate"] * sum(
                tree_result(tree, features)["score"] for tree in self.program["trees"])
        return result

    def raw_action(self, board):
        if self.program["kind"] != "board_decision_tree":
            raise ValueError("Move-scoring policies are defined only over legal moves.")
        scores = self.scores(board)
        return max(range(9), key=lambda move: scores[move])

    def __call__(self, board):
        moves = legal_moves(board)
        if not moves:
            raise ValueError("No moves remain; the game is over.")
        scores = self.scores(board)
        return max(moves, key=lambda move: scores[move])

    @classmethod
    def load(cls, path):
        return cls(read_json(path))


def node_count(tree):
    if "feature" not in tree:
        return 1
    return 1 + node_count(tree["left"]) + node_count(tree["right"])


def program_size(program):
    return sum(node_count(tree) for tree in program["trees"])


def condition_text(program, feature, threshold):
    mode = program["features"]
    if mode.startswith("board_") and feature < 9:
        name = CELL_NAMES[feature]
        return f"the {name} cell contains the rival's mark" if threshold < 0 else f"the {name} cell does not contain our mark"
    name = feature_names(mode)[feature]
    if mode == "move_after_effects" and feature >= 7:
        return f"{name.lower()} <= {threshold:g}"
    return f"{name.lower()} is false"


def program_text(program):
    """A complete readable rendering, including masking and tie rules."""
    lines = [program["name"], "=" * len(program["name"]), "",
             "X means us, O the rival. Cell numbers run 1-9 in reading order.",
             "Only empty cells are candidates. The lowest cell number breaks score ties.",
             "Feature definitions and their implementation cost are part of this program.", ""]
    if program["kind"] == "board_decision_tree":
        lines += ["Follow the conditions to a leaf, then choose the legal cell with the largest preference.",
                  "If every legal preference is zero, choose the lowest-numbered legal cell.", ""]
    else:
        lines += ["For each legal move, evaluate every score tree below.",
                  f"Final move score = {program['learning_rate']:g} x sum of tree scores.",
                  "Choose the legal move with the largest final score.", ""]

    def render(tree, indent):
        if "feature" in tree:
            lines.append(indent + "IF " + condition_text(program, tree["feature"], tree["threshold"]) + ":")
            render(tree["left"], indent + "    ")
            lines.append(indent + "ELSE:")
            render(tree["right"], indent + "    ")
        elif "score" in tree:
            lines.append(indent + f"score = {tree['score']:.6f}")
        else:
            preferences = ", ".join(f"cell {move + 1}: {score:.6f}"
                                    for move, score in enumerate(tree["move_preferences"]))
            lines.append(indent + "preferences = " + preferences)

    for index, tree in enumerate(program["trees"], 1):
        lines.append(f"Tree {index}")
        render(tree, "    ")
        lines.append("")
    return "\n".join(lines)
