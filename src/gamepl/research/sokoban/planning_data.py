"""Fresh layout-level holdout for the full-board planning follow-up."""

from dataclasses import asdict
import json
import random

import numpy as np

from gamepl.games.sokoban import solved, step
from gamepl.players.sokoban_planner import state_features
from gamepl.research.sokoban.data import generate_levels, layout_key, load_levels
from gamepl.research.sokoban.features import board_features
from gamepl.research.sokoban.solver import distances, states


def fresh_levels(count, seed, excluded):
    keys = {layout_key(level) for level in excluded}
    candidates = generate_levels(count + len(keys), seed)
    result = [level for level in candidates if layout_key(level) not in keys][:count]
    if len(result) != count:
        raise ValueError("Insufficient fresh layouts.")
    return result


def prepare(folder, plan, baseline):
    excluded = load_levels(baseline / "00_benchmark/levels.json")
    levels = fresh_levels(sum(plan["split_counts"]), plan["level_seed"], excluded)
    shuffled = list(range(len(levels)))
    random.Random(plan["split_seed"]).shuffle(shuffled)
    ntrain, nval, _ = plan["split_counts"]
    splits = {i: "train" if j < ntrain else "validation" if j < ntrain + nval else "test"
              for j, i in enumerate(shuffled)}
    boards, geometry, targets, rows, level_records, cases = [], [], [], [], [], []
    audit = {"valid_configurations": 0, "solvable_configurations": 0, "bellman_errors": 0,
             "overlap_with_old_layout_groups": 0, "maximum_valid_states_per_layout": 0}
    keys = {layout_key(l) for l in excluded}
    for i, level in enumerate(levels):
        assert layout_key(level) not in keys
        table = distances(level)
        domain = list(states(level))
        positive, negative = [], []
        errors = 0
        for state in domain:
            (positive if state in table else negative).append(state)
            next_ds = [table[t] for a in range(4) if (t := step(level, state, a)) is not None and t in table]
            expected = 0 if solved(level, state) else min(next_ds) + 1 if next_ds else None
            errors += expected != table.get(state)
        if errors:
            raise ValueError("Fresh reference failed its finite-state Bellman audit.")
        audit["valid_configurations"] += len(domain)
        audit["solvable_configurations"] += len(table)
        audit["maximum_valid_states_per_layout"] = max(audit["maximum_valid_states_per_layout"], len(domain))
        level_records.append({**asdict(level), "id": i, "split": splits[i], "valid_states": len(domain),
                              "solvable_states": len(table), "maximum_distance": max(table.values())})
        rng = random.Random(plan["sample_seed"] + i)
        chosen = rng.sample(positive, min(plan["states_per_class"], len(positive)))
        chosen += rng.sample(negative, min(plan["states_per_class"], len(negative)))
        for state in chosen:
            boards.append(board_features(level, state))
            geometry.append(state_features(level, state))
            targets.append(table.get(state, plan["deadlock_target"]) / 32)
            rows.append({"level": i, "split": splits[i], "player": state.player, "boxes": state.boxes,
                         "distance": table.get(state), "solvable": state in table})
        eligible = sorted(s for s, d in table.items() if d >= 4 and not any(b in level.goals for b in s.boxes))
        starts = random.Random(plan["case_seed"] + i).sample(eligible, plan["cases_per_level"])
        cases.extend({"level": i, "split": splits[i], "player": s.player, "boxes": s.boxes,
                      "distance": table[s]} for s in starts)
        if (i + 1) % 25 == 0 or i == len(levels) - 1:
            print(f"Fresh benchmark {i + 1}/{len(levels)} layouts audited.", flush=True)
    for name, value in (("levels.json", level_records), ("cases.json", cases), ("audit.json", audit)):
        (folder / name).write_text(json.dumps(value, indent=2) + "\n")
    (folder / "states.jsonl").write_text("".join(json.dumps(row) + "\n" for row in rows))
    np.savez_compressed(folder / "examples.npz", boards=np.asarray(boards), geometry=np.asarray(geometry),
                        target=np.asarray(targets, dtype=np.float32), split=np.asarray([r["split"] for r in rows]))
    return audit
