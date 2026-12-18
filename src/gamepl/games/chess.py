"""Original king-and-rook versus king rules, a scoped 8x8 Chess endgame.

Square 0 is a1. White owns king+rook, Black owns king. No other material,
castling or pawn rules are represented. A missing rook is encoded as -1.
"""

from dataclasses import dataclass
from functools import lru_cache

KING_MOVES = tuple(tuple(sorted(rr * 8 + cc for rr in range(max(0, r - 1), min(8, r + 2))
    for cc in range(max(0, c - 1), min(8, c + 2)) if (rr, cc) != (r, c))) for r in range(8) for c in range(8))
KING_MASKS = tuple(sum(1 << q for q in moves) for moves in KING_MOVES)
RAYS = tuple(tuple(tuple((r + dr * n) * 8 + c + dc * n for n in range(1, 8)
    if 0 <= r + dr * n < 8 and 0 <= c + dc * n < 8) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    for r in range(8) for c in range(8))


def _rook_mask(rook, king):
    value = 0
    for ray in RAYS[rook]:
        for square in ray:
            if square == king:
                break
            value |= 1 << square
    return value


ROOK_MASKS = tuple(tuple(_rook_mask(r, k) for k in range(64)) for r in range(64))
TRANSFORMS = tuple(tuple((lambda r, c, t: (r, c) if t == 0 else (c, 7-r) if t == 1 else
    (7-r, 7-c) if t == 2 else (7-c, r) if t == 3 else (r, 7-c) if t == 4 else
    (7-c, 7-r) if t == 5 else (7-r, c) if t == 6 else (c, r))(*divmod(s, 8), t)
    for s in range(64)) for t in range(8))
TRANSFORMS = tuple(tuple(r * 8 + c for r, c in transform) for transform in TRANSFORMS)


@dataclass(frozen=True, order=True)
class State:
    white_king: int
    rook: int
    black_king: int
    turn: int = 0  # 0 White, 1 Black.


@dataclass(frozen=True, order=True)
class Move:
    piece: str
    destination: int


def legal_position(s):
    w, r, b, turn = s.white_king, s.rook, s.black_king, s.turn
    if not (0 <= w < 64 and 0 <= b < 64 and -1 <= r < 64 and turn in (0, 1)):
        return False
    if w == b or KING_MASKS[w] & (1 << b) or r in (w, b):
        return False
    # Black cannot have left itself in check on the preceding move.
    return r == -1 or turn == 1 or not (ROOK_MASKS[r][w] & (1 << b))


def in_check(s):
    return s.turn == 1 and s.rook >= 0 and bool(ROOK_MASKS[s.rook][s.white_king] & (1 << s.black_king))


def legal_moves(s):
    if not legal_position(s):
        raise ValueError("Illegal KRK position.")
    w, r, b = s.white_king, s.rook, s.black_king
    result = []
    if s.turn == 0:
        result.extend(Move("K", q) for q in KING_MOVES[w] if q not in (r, b) and not KING_MASKS[q] & (1 << b))
        if r >= 0:
            for ray in RAYS[r]:
                for q in ray:
                    if q in (w, b):
                        break
                    result.append(Move("R", q))
    else:
        for q in KING_MOVES[b]:
            if q == w or KING_MASKS[w] & (1 << q):
                continue
            if q == r or r < 0 or not ROOK_MASKS[r][w] & (1 << q):
                result.append(Move("k", q))
    return tuple(sorted(result))


def apply_unchecked(s, move):
    if s.turn == 0:
        return State(move.destination if move.piece == "K" else s.white_king,
                     move.destination if move.piece == "R" else s.rook, s.black_king, 1)
    return State(s.white_king, -1 if move.destination == s.rook else s.rook, move.destination, 0)


def step(s, move):
    if move not in legal_moves(s):
        raise ValueError("Illegal Chess move.")
    return apply_unchecked(s, move)


@lru_cache(maxsize=100000)
def terminal(s):
    if s.rook < 0:
        return "insufficient_material"
    if not legal_moves(s):
        return "checkmate" if in_check(s) else "stalemate"
    return None


def state_id(s):
    if s.rook < 0:
        raise ValueError("Two kings are an analytic draw outside the KRK array.")
    return ((s.white_king * 64 + s.rook) * 64 + s.black_king) * 2 + s.turn


def from_id(i):
    turn, i = i % 2, i // 2
    b, i = i % 64, i // 64
    return State(i // 64, i % 64, b, turn)


def canonical_id(s):
    return min(((t[s.white_king] * 64 + t[s.rook]) * 64 + t[s.black_king]) * 2 + s.turn for t in TRANSFORMS)


def square_name(square):
    return "abcdefgh"[square % 8] + str(square // 8 + 1)


def move_name(move):
    return move.piece.upper() + square_name(move.destination)


def to_fen(s):
    pieces = {s.white_king: "K", s.black_king: "k"}
    if s.rook >= 0:
        pieces[s.rook] = "R"
    rows = []
    for rank in range(7, -1, -1):
        row, empty = "", 0
        for file in range(8):
            piece = pieces.get(rank * 8 + file)
            if piece:
                row += (str(empty) if empty else "") + piece
                empty = 0
            else:
                empty += 1
        rows.append(row + (str(empty) if empty else ""))
    return "/".join(rows) + (" w" if s.turn == 0 else " b") + " - - 0 1"


def parse_fen(text):
    fields = text.split()
    if len(fields) != 6 or fields[1] not in ("w", "b") or fields[2:4] != ["-", "-"]:
        raise ValueError("Use a KRK FEN without castling or en-passant rights.")
    ranks, pieces = fields[0].split("/"), {"K": [], "R": [], "k": []}
    if len(ranks) != 8:
        raise ValueError("A Chess board has eight ranks.")
    for rank, row in zip(range(7, -1, -1), ranks):
        file = 0
        for char in row:
            if char in "12345678":
                file += int(char)
            elif char in pieces and file < 8:
                pieces[char].append(rank * 8 + file)
                file += 1
            else:
                raise ValueError("Only White king/rook and Black king are supported.")
        if file != 8:
            raise ValueError("Invalid FEN rank.")
    if len(pieces["K"]) != 1 or len(pieces["k"]) != 1 or len(pieces["R"]) > 1:
        raise ValueError("Require two kings and at most one White rook.")
    s = State(pieces["K"][0], pieces["R"][0] if pieces["R"] else -1, pieces["k"][0], int(fields[1] == "b"))
    if not legal_position(s):
        raise ValueError("Illegal KRK FEN position.")
    if fields[4:] != ["0", "1"]:
        raise ValueError("This position-only pilot accepts initial FEN counters 0 1.")
    return s
