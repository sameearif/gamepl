"""Learned KRK values, two-ply play, and an explicitly tablebase-certified mode."""

import json
from functools import lru_cache
from pathlib import Path

import numpy as np
import torch
from torch import nn

from gamepl.games.chess import (KING_MASKS, ROOK_MASKS, State, apply_unchecked, canonical_id,
    from_id, in_check, legal_moves, terminal)

GEOMETRY_NAMES = ("white king rank", "white king file", "rook rank", "rook file", "black king rank", "black king file",
    "black to move", "king Chebyshev distance", "king Manhattan distance", "rook-black rank gap", "rook-black file gap",
    "white-rook Chebyshev distance", "black distance from edge", "white distance from edge", "rook attacks black",
    "rook protected by king", "black on corner", "kings same rank", "kings same file", "rook same rank as white king",
    "rook same file as white king", "black king legal mobility")


def features(s):
    if s.rook < 0:
        raise ValueError("KK is a terminal draw, not a learned KRK state.")
    return canonical_features(canonical_id(s))


@lru_cache(maxsize=70000)
def canonical_features(index):
    s = from_id(index)
    w, r, b = s.white_king, s.rook, s.black_king
    wr, wc, rr, rc, br, bc = w // 8, w % 8, r // 8, r % 8, b // 8, b % 8
    edge = lambda row, col: min(row, col, 7 - row, 7 - col)
    mobility = 0
    # Black-to-move is legal for either side's valid placement, allowing geometric mobility.
    for move in legal_moves(State(w, r, b, 1)):
        mobility += 1
    geometry = [wr / 7, wc / 7, rr / 7, rc / 7, br / 7, bc / 7, s.turn,
        max(abs(wr-br), abs(wc-bc)) / 7, (abs(wr-br) + abs(wc-bc)) / 14,
        abs(rr-br) / 7, abs(rc-bc) / 7, max(abs(wr-rr), abs(wc-rc)) / 7,
        edge(br, bc) / 3, edge(wr, wc) / 3, bool(ROOK_MASKS[r][w] & (1 << b)),
        bool(KING_MASKS[w] & (1 << r)), br in (0, 7) and bc in (0, 7), wr == br, wc == bc,
        rr == wr, rc == wc, mobility / 8]
    board = np.zeros(192, dtype=np.float32)
    board[w], board[64 + r], board[128 + b] = 1., 1., 1.
    return np.concatenate((board, np.asarray(geometry, dtype=np.float32)))


class ChessNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(214, 128), nn.ReLU(), nn.Linear(128, 128), nn.ReLU(),
                                    nn.Linear(128, 1), nn.Softplus())

    def forward(self, x):
        return self.layers(x).squeeze(-1)


def leaf_values(tree, x):
    result = np.zeros(len(x))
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


def program_values(program, x):
    used = np.column_stack((x[:, :192], x[:, 198])) if program["input"] == "board" else x[:, 192:]
    return program["rate"] * sum(leaf_values(t, used) for t in program["trees"])


class NeuralValue:
    def __init__(self, network):
        self.network = network.eval()
        self.cache = {}

    def batch(self, x):
        with torch.no_grad():
            return np.concatenate([self.network(torch.from_numpy(x[i:i + 2048])).numpy() for i in range(0, len(x), 2048)])

    @classmethod
    def load(cls, path):
        saved = torch.load(path, map_location="cpu", weights_only=True)
        if saved["architecture"] != "krk_214_128_128_value_v1":
            raise ValueError("Unknown Chess architecture.")
        network = ChessNetwork()
        network.load_state_dict(saved["state_dict"])
        return cls(network)


class ProgramValue:
    def __init__(self, program):
        if program.get("language_version") != 1 or program.get("game") != "chess_krk_value":
            raise ValueError("Unsupported KRK heuristic program.")
        self.program = program
        self.cache = {}

    def batch(self, x):
        return program_values(self.program, x)

    @classmethod
    def load(cls, path):
        return cls(json.loads(Path(path).read_text()))


def values(model, states):
    result, unknown, indices = np.zeros(len(states)), {}, []
    for i, s in enumerate(states):
        outcome = terminal(s)
        if outcome:
            result[i] = 0 if outcome == "checkmate" else 48
        else:
            key = canonical_id(s)
            if key not in model.cache:
                unknown[key] = features(s)
            indices.append((i, key))
    if unknown:
        predicted = model.batch(np.asarray(list(unknown.values()))) * 32
        if not np.isfinite(predicted).all():
            raise ValueError("Nonfinite learned Chess value.")
        model.cache.update(zip(unknown, np.clip(predicted, .01, 47.99)))
    for i, key in indices:
        result[i] = model.cache[key]
    return result


def choose(model, s, table=None, certified=False, history=()):
    moves = legal_moves(s)
    if not moves:
        raise ValueError("No legal moves in terminal Chess position.")
    if certified:
        if table is None:
            raise ValueError("Certified play requires the exact tablebase; it is not oracle-free.")
        eligible = table.optimal_moves(s)
    else:
        eligible = moves
    if len(eligible) == 1:
        return eligible[0]
    next_states = [apply_unchecked(s, m) for m in eligible]
    # Two-ply minimax: White minimizes mate distance; Black maximizes it.
    grandchildren, groups, fixed = [], [], {}
    for i, child in enumerate(next_states):
        if terminal(child):
            fixed[i] = 0. if terminal(child) == "checkmate" else 48.
        else:
            start = len(grandchildren)
            grandchildren.extend(apply_unchecked(child, reply) for reply in legal_moves(child))
            groups.append((i, start, len(grandchildren), child.turn))
    predicted = values(model, grandchildren) if grandchildren else np.array([])
    scored = np.zeros(len(eligible))
    for i, value in fixed.items():
        scored[i] = value
    for i, start, end, child_turn in groups:
        scored[i] = (predicted[start:end].max() if child_turn == 1 else predicted[start:end].min()) + 2
    # A history cost discourages the learned policy from repeating an actual position.
    # Exact certification is applied first, so this cannot override its progress constraint.
    seen = set(history)
    for i, child in enumerate(next_states):
        if child in seen:
            scored[i] += 48 if s.turn == 0 else -48
    index = int(scored.argmin() if s.turn == 0 else scored.argmax())
    return eligible[index]


def program_text(program):
    lines = [program["method"], "", "value = rate * sum(scalar tree leaves), interpreted as distance/32.",
        f"rate = {program['rate']}", "Features are computed after D4 canonicalization; no reference distances are features.",
        "Terminal checkmate gets value 0; stalemate/KK get 48. Nonterminal estimates are clipped to [.01,47.99] plies.",
        "Generate legal moves and two-ply replies; White minimizes worst-case distance, Black maximizes best-case distance.",
        "Actual position repetition adds +48 for White or -48 for Black. Fixed piece/destination order breaks ties.",
        "CERTIFIED MODE FIRST restricts candidates to exact tablebase-optimal moves. It requires runtime oracle access.",
        "UNSHIELDED MODE uses no tablebase. Both modes use this full two-ply/history wrapper, outside tree-node counts.", ""]
    def render(tree, indent):
        if "feature" not in tree:
            lines.append(indent + f"return {tree['value']:.17g}")
            return
        f = tree["feature"]
        name = GEOMETRY_NAMES[f] if program["input"] == "geometry" else ("black to move" if f == 192 else f"{('white king', 'white rook', 'black king')[f // 64]} at square {f % 64}")
        lines.append(indent + f"IF {name} <= {tree['threshold']:.17g}:")
        render(tree["left"], indent + "  ")
        lines.append(indent + "ELSE:")
        render(tree["right"], indent + "  ")
    for i, tree in enumerate(program["trees"], 1):
        lines.append(f"Tree {i}")
        render(tree, "  ")
    return "\n".join(lines) + "\n"
