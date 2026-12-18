"""Independent rule audit only. python-chess is never a game/runtime engine."""

import json
import random

from gamepl.games.chess import State, apply_unchecked, in_check, legal_moves, legal_position, to_fen


def audit(count=10000, seed=234199):
    import chess  # Development-only oracle for validation of our own rules.
    rng, valid, edges = random.Random(seed), 0, 0
    for _ in range(count):
        s = State(rng.randrange(64), rng.randrange(-1, 64), rng.randrange(64), rng.randrange(2))
        board = chess.Board(to_fen(s))
        if legal_position(s) != board.is_valid():
            raise ValueError(f"Rule-validity disagreement: {s} / {board.status()}")
        if not legal_position(s):
            continue
        valid += 1
        own = legal_moves(s)
        mapped = {}
        for m in own:
            origin = s.white_king if m.piece == "K" else s.rook if m.piece == "R" else s.black_king
            mapped[chess.Move(origin, m.destination)] = m
        if set(mapped) != set(board.legal_moves) or in_check(s) != board.is_check():
            raise ValueError(f"Rule move/check disagreement: {to_fen(s)}")
        for external, move in mapped.items():
            board.push(external)
            following = apply_unchecked(s, move)
            expected = chess.Board(to_fen(following))
            if board.board_fen() != expected.board_fen() or board.turn != expected.turn:
                raise ValueError("Rule successor disagreement.")
            board.pop()
            edges += 1
    return {"positions_sampled": count, "legal_positions_checked": valid, "successors_checked": edges,
            "disagreements": 0, "seed": seed, "independent_oracle": f"python-chess {chess.__version__}",
            "role": "test-only differential audit; no imported game engine, downloaded tablebase or Stockfish at runtime"}
