"""Exact KRK retrograde minimax distance-to-mate, generated locally."""

from collections import deque
import json
import hashlib
from pathlib import Path
import shutil

import numpy as np

from gamepl.games.chess import (KING_MOVES, RAYS, State, apply_unchecked, from_id,
    in_check, legal_moves, legal_position, state_id, TRANSFORMS)

SIZE = 64 ** 3 * 2


def predecessors(s):
    w, r, b = s.white_king, s.rook, s.black_king
    if s.turn == 0:
        for previous in KING_MOVES[b]:
            yield State(w, r, previous, 1)
    else:
        for previous in KING_MOVES[w]:
            yield State(previous, r, b, 0)
        for ray in RAYS[r]:
            for previous in ray:
                if previous in (w, b):
                    break
                yield State(w, previous, b, 0)


class Tablebase:
    def __init__(self, dtm):
        self.dtm = dtm

    def distance(self, s):
        if not legal_position(s):
            raise ValueError("Cannot query illegal position.")
        if s.rook < 0:
            return None
        value = int(self.dtm[state_id(s)])
        if value == -2:
            raise ValueError("Missing legal tablebase state.")
        return value if value >= 0 else None

    def value(self, s):
        d = self.distance(s)
        return 48 if d is None else d

    def optimal_moves(self, s):
        moves = legal_moves(s)
        if not moves:
            return ()
        values = [self.value(apply_unchecked(s, move)) for move in moves]
        best = min(values) if s.turn == 0 else max(values)
        return tuple(move for move, value in zip(moves, values) if value == best)

    @classmethod
    def load(cls, path):
        return cls(np.load(path)["dtm"])


def build(folder):
    dtm = np.full(SIZE, -2, dtype=np.int16)  # -2 illegal; -1 theoretical draw.
    remaining, largest = np.zeros(SIZE, dtype=np.uint8), np.zeros(SIZE, dtype=np.int16)
    queue = deque()
    mates = 0
    for i in range(SIZE):
        s = from_id(i)
        if not legal_position(s):
            continue
        dtm[i] = -1
        if s.turn == 1:
            moves = legal_moves(s)
            remaining[i] = len(moves)
            if not moves and in_check(s):
                dtm[i] = 0
                mates += 1
                queue.append(i)
    print(f"KRK retrograde: {int((dtm != -2).sum()):,} legal states, {mates} checkmates.", flush=True)
    solved = 0
    while queue:
        child = queue.popleft()
        d = int(dtm[child])
        for previous in predecessors(from_id(child)):
            # IDs are in bounds; array legality rejects overlapping/checked parents.
            parent = state_id(previous)
            if dtm[parent] != -1:
                continue
            if previous.turn == 0:
                dtm[parent] = d + 1
                queue.append(parent)
            else:
                remaining[parent] -= 1
                largest[parent] = max(int(largest[parent]), d)
                if remaining[parent] == 0:
                    dtm[parent] = int(largest[parent]) + 1
                    queue.append(parent)
        solved += 1
        if solved % 50000 == 0:
            print(f"KRK retrograde: propagated {solved:,} winning states.", flush=True)
    table = Tablebase(dtm)
    errors = 0
    for i in np.flatnonzero(dtm != -2):
        s = from_id(int(i))
        moves = legal_moves(s)
        if not moves:
            expected = 0 if in_check(s) else None
        else:
            children = [table.distance(apply_unchecked(s, m)) for m in moves]
            wins = [d for d in children if d is not None]
            expected = (min(wins) + 1 if wins else None) if s.turn == 0 else (max(wins) + 1 if len(wins) == len(children) else None)
        errors += table.distance(s) != expected
    if errors:
        raise ValueError(f"KRK tablebase violates {errors} minimax Bellman equations.")
    ids = np.flatnonzero(dtm != -2)
    w, r, b, turn = ids // (64 * 64 * 2), (ids // (64 * 2)) % 64, (ids // 2) % 64, ids % 2
    symmetry_errors = 0
    for transform in TRANSFORMS:
        t = np.asarray(transform)
        transformed = ((t[w] * 64 + t[r]) * 64 + t[b]) * 2 + turn
        symmetry_errors += int((dtm[ids] != dtm[transformed]).sum())
    if symmetry_errors or dtm.max() >= 48:
        raise ValueError("KRK symmetry or finite draw-penalty bound failed.")
    np.savez_compressed(folder / "tablebase.npz", dtm=dtm)
    summary = {"legal_states": int((dtm != -2).sum()), "white_winning_states": int((dtm >= 0).sum()),
               "drawn_states": int((dtm == -1).sum()), "checkmates": mates,
               "maximum_dtm_plies": int(dtm.max()), "minimax_bellman_errors": int(errors), "d4_errors": symmetry_errors,
               "scope": "KRK position-only theory; KK is an analytic draw; no history/clock in table keys"}
    (folder / "audit.json").write_text(json.dumps(summary, indent=2) + "\n")
    return table


def cached_build(folder):
    """Reuse only the same builder/rules bytes and verified reference outputs."""
    from gamepl.games import chess as rules
    source = hashlib.sha256(Path(__file__).read_bytes() + Path(rules.__file__).read_bytes()).hexdigest()
    cache = Path("outputs/chess/_reference_cache") / source
    marker = cache / "cache_manifest.json"
    if marker.exists():
        record = json.loads(marker.read_text())
        for name, expected in record["files"].items():
            if hashlib.sha256((cache / name).read_bytes()).hexdigest() != expected:
                raise ValueError("Changed exact-reference cache.")
    else:
        if cache.exists() and any(cache.iterdir()):
            raise ValueError("Interrupted reference-cache build preserved; use a separate clean cache path.")
        cache.mkdir(parents=True, exist_ok=True)
        build(cache)
        record = {"builder_rules_sha256": source, "files": {name: hashlib.sha256((cache / name).read_bytes()).hexdigest()
                  for name in ("tablebase.npz", "audit.json")}}
        marker.write_text(json.dumps(record, indent=2) + "\n")
    for name in ("tablebase.npz", "audit.json", "cache_manifest.json"):
        shutil.copyfile(cache / name, folder / name)
    return Tablebase.load(folder / "tablebase.npz")
