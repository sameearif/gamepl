"""Fixed two-box level-family splits and exactly labeled finite state domains."""

from dataclasses import asdict
import json
import random

import numpy as np

from gamepl.games.sokoban import Level, State, solved, step
from gamepl.research.sokoban.features import board_features, flood, move_features
from gamepl.research.sokoban.solver import distances, optimal_moves, states


def layout_key(level):
    """Full D4 canonicalization includes both walls and goals, not player/boxes."""
    if level.width != level.height:
        raise ValueError("Canonical benchmark layouts must be square.")
    n = level.width
    versions = []
    for reflect in (False, True):
        for rotations in range(4):
            def transform(p):
                r, c = divmod(p, n)
                if reflect:
                    c = n - 1 - c
                for _ in range(rotations):
                    r, c = c, n - 1 - r
                return r * n + c
            versions.append((tuple(sorted(map(transform, level.floor))), tuple(sorted(map(transform, level.goals)))))
    return min(versions)


def generate_levels(count=60, seed=271828):
    rng, result, seen = random.Random(seed), [], set()
    interior = [r * 6 + c for r in range(1, 5) for c in range(1, 5)]
    for _ in range(100000):
        floor = tuple(sorted(set(interior) - set(rng.sample(interior, rng.randint(0, 3)))))
        goals = tuple(sorted(rng.sample(floor, 2)))
        level = Level(6, 6, floor, goals, f"Warehouse {len(result) + 1:02d}")
        key = layout_key(level)
        if key in seen or len(flood(level, floor[0])) != len(floor):
            continue
        table = distances(level)
        decisions = [s for s, d in table.items() if d >= 4 and not any(b in goals for b in s.boxes)]
        if len(decisions) < 24 or max(table.values()) < 10:
            continue
        seen.add(key)
        result.append(level)
        if len(result) == count:
            return result
    raise RuntimeError("Could not generate enough distinct solvable layouts.")


def prepare(folder, plan):
    levels = generate_levels(plan["levels"], plan["level_seed"])
    indices = list(range(len(levels)))
    random.Random(plan["split_seed"]).shuffle(indices)
    split = {i: "train" if j < 40 else "validation" if j < 50 else "test" for j, i in enumerate(indices)}
    rows, x, legal, optimal, boards, records, cases = [], [], [], [], [], [], []
    totals = {"valid_configurations": 0, "solvable_configurations": 0, "bellman_errors": 0}
    for i, level in enumerate(levels):
        table = distances(level)
        all_states = list(states(level))
        totals["valid_configurations"] += len(all_states)
        totals["solvable_configurations"] += len(table)
        # Exhaustive finite-domain audit: exact Bellman equation and deadlock closure.
        errors = 0
        for state in all_states:
            next_distances = [table.get(t) for a in range(4) if (t := step(level, state, a)) is not None]
            finite = [d for d in next_distances if d is not None]
            expected = 0 if solved(level, state) else 1 + min(finite) if finite else None
            errors += table.get(state) != expected
        totals["bellman_errors"] += errors
        assert not errors, "Reference graph violates shortest-path Bellman equations."
        records.append({**asdict(level), "id": i, "split": split[i], "valid_states": len(all_states),
                        "solvable_states": len(table), "deadlocked_states": len(all_states) - len(table),
                        "maximum_distance": max(table.values()), "bellman_errors": errors})
        for state in sorted(table):
            if solved(level, state):
                continue
            features, mask = move_features(level, state)
            target = np.zeros(4, dtype=bool)
            target[list(optimal_moves(level, state, table))] = True
            assert target.any() and not (target & ~mask).any()
            rows.append({"level": i, "player": state.player, "boxes": state.boxes, "distance": table[state], "split": split[i]})
            x.append(features)
            legal.append(mask)
            optimal.append(target)
            boards.append(board_features(level, state))
        eligible = sorted(s for s, d in table.items() if d >= 4 and not any(b in level.goals for b in s.boxes))
        chosen = random.Random(plan["rollout_seed"] + i).sample(eligible, plan["cases_per_level"])
        cases.extend({"level": i, "player": s.player, "boxes": s.boxes, "distance": table[s], "split": split[i]} for s in chosen)
        print(f"Prepared level {i + 1}/{len(levels)}: {len(table)} solvable states ({split[i]}).", flush=True)
    (folder / "levels.json").write_text(json.dumps(records, indent=2) + "\n")
    (folder / "states.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    (folder / "rollout_cases.json").write_text(json.dumps(cases, indent=2) + "\n")
    (folder / "reference_audit.json").write_text(json.dumps(totals, indent=2) + "\n")
    np.savez_compressed(folder / "examples.npz", features=np.asarray(x), legal=np.asarray(legal),
                        optimal=np.asarray(optimal), boards=np.asarray(boards),
                        split=np.asarray([r["split"] for r in rows]))
    return totals


def load_levels(path):
    records = json.loads(path.read_text())
    return [Level(r["width"], r["height"], tuple(r["floor"]), tuple(r["goals"]), r["name"]) for r in records]
