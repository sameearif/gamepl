"""Episode-disjoint closed-loop normal/stress tests and separate probe fidelity."""

from dataclasses import asdict
import json
import random

import numpy as np
import torch

from gamepl.games.space_invaders import Config, HEIGHT, SHIP_W, WIDTH, initial, step
from gamepl.players.space_invaders_players import (NeuralPlayer, ProgramPlayer, program_scores, reactive_action, reference_action)
from gamepl.research.space_invaders.learning import METHODS, scores


def rollout(player, spec):
    cfg = Config(**spec["config"])
    state, trace, hits = initial(spec["seed"], cfg), [], 0
    while state.outcome == "live":
        action = int(player(state, cfg))
        if action not in range(6):
            return {"outcome": "illegal", "ticks": state.tick, "score": state.score, "lives": state.lives,
                    "aliens_remaining": state.alive.bit_count(), "trace": trace, "hits_taken": hits}
        before = state.lives
        state = step(state, action, cfg)
        hits += before - state.lives
        if not (SHIP_W <= state.player <= WIDTH - SHIP_W):
            raise ValueError("Player escaped the shooter arena.")
        if state.tick % 15 == 0 or state.outcome != "live":
            trace.append({"action": action, "state": asdict(state)})
    return {"outcome": state.outcome, "ticks": state.tick, "score": state.score, "lives": state.lives,
            "aliens_remaining": state.alive.bit_count(), "trace": trace, "hits_taken": hits}


def random_player(seed):
    rng, count, action = random.Random(seed), 0, 3
    def choose(state, cfg):
        nonlocal count, action
        if count % 8 == 0:
            action = rng.choice((1, 3, 5))  # Fair baseline also holds fire.
        count += 1
        return action
    return choose


def evaluate(root, folder, plan, split):
    torch.set_num_threads(2)
    data = np.load(root / "00_benchmark/decisions.npz")
    mask = data["split"] == split
    x, labels, family = data["x"][mask], data["labels"][mask], data["family"][mask]
    scenarios = json.loads((root / "00_benchmark/scenarios.json").read_text())
    controllers = []
    for seed in plan["teacher_seeds"]:
        base = root / f"teacher_seed_{seed}"
        teacher = NeuralPlayer.load(base / "01_teacher/policy.pt")
        teacher_actions = scores(teacher.network, x).argmax(axis=1)
        controllers.append((seed, "neural_teacher", teacher, teacher_actions, teacher_actions))
        for method in METHODS:
            player = ProgramPlayer.load(base / f"02_programs/{method}/selected_program.json")
            actions = program_scores(player.program, x).argmax(axis=1)
            controllers.append((seed, method, player, actions, teacher_actions))
    controllers += [("reference", "predictive_reference", reference_action, labels, labels),
                    ("reference", "reactive_reference", reactive_action, None, None),
                    ("reference", "random_hold_fire", None, None, None)]
    summaries, episodes, counterexamples = [], [], []
    for seed, name, player, actions, teacher_actions in controllers:
        row = {"seed": seed, "policy": name}
        for kind in ("natural", "threat_probe"):
            selected = family == kind
            row[kind + "_states"] = int(selected.sum())
            if actions is not None:
                row[kind + "_reference_agreement"] = float((actions[selected] == labels[selected]).mean())
                row[kind + "_teacher_agreement"] = float((actions[selected] == teacher_actions[selected]).mean())
        for regime, key in (("normal", split), ("stress", split + "_stress")):
            results = []
            for i, spec in enumerate(scenarios[key]):
                active = random_player(spec["seed"] + plan["baseline_seed"]) if player is None else player
                result = rollout(active, spec)
                trace = result.pop("trace")
                results.append(result)
                episodes.append({"seed": seed, "policy": name, "regime": regime, "episode": i,
                                 "scenario_seed": spec["seed"], **result, "trace": trace if i < 2 else []})
                if result["outcome"] != "cleared" and sum(e["seed"] == seed and e["policy"] == name and e["regime"] == regime for e in counterexamples) < 2:
                    counterexamples.append({"seed": seed, "policy": name, "regime": regime, "episode": i,
                                           "scenario": spec, **result, "trace": trace})
            row[regime] = {"episodes": len(results), "cleared": sum(r["outcome"] == "cleared" for r in results),
                "clear_rate": sum(r["outcome"] == "cleared" for r in results) / len(results),
                "mean_score": float(np.mean([r["score"] for r in results])),
                "mean_ticks": float(np.mean([r["ticks"] for r in results])),
                "mean_hits_taken": float(np.mean([r["hits_taken"] for r in results])),
                "outcomes": {o: sum(r["outcome"] == o for r in results) for o in sorted({r["outcome"] for r in results})}}
        summaries.append(row)
        print(f"{split} shooter {seed}/{name}: normal {row['normal']['cleared']}/{row['normal']['episodes']}, "
              f"stress {row['stress']['cleared']}/{row['stress']['episodes']} cleared.", flush=True)
    failures = []
    for row in summaries:
        if row["policy"] in ("neural_teacher", "trajectory_tree", "squared_ensemble", "ranking_ensemble"):
            checks = {"normal_clear_rate": row["normal"]["clear_rate"] >= plan["minimum_clear_rate"],
                      "no_illegal_actions": not row["normal"]["outcomes"].get("illegal", 0) and not row["stress"]["outcomes"].get("illegal", 0)}
            if row["policy"] == "neural_teacher":
                checks["natural_fidelity"] = row["natural_reference_agreement"] >= plan["min_neural_fidelity"]
                checks["probe_fidelity"] = row["threat_probe_reference_agreement"] >= plan["min_neural_probe_fidelity"]
            else:
                checks["natural_fidelity"] = row["natural_teacher_agreement"] >= plan["min_program_fidelity"]
                checks["probe_fidelity"] = row["threat_probe_teacher_agreement"] >= plan["min_program_probe_fidelity"]
            if not all(checks.values()):
                failures.append({"seed": row["seed"], "policy": row["policy"], "checks": checks})
        if row["policy"] == "predictive_reference" and row["normal"]["clear_rate"] < plan["minimum_clear_rate"]:
            failures.append({"policy": row["policy"], "reason": "reference itself failed the normal-wave quality floor"})
    for name, value in (("summary.json", summaries), ("episodes.json", episodes), ("counterexamples.json", counterexamples),
                        ("gate.json", {"passed": not failures, "split": split, "failures": failures,
                         "scope": "bounded single-wave, trajectory-informed supervised control; stress descriptive, no reference override"})):
        (folder / name).write_text(json.dumps(value, indent=2) + "\n")
    if failures:
        raise ValueError(f"Space Invaders {split} gate failed. Preserve diagnostics and stop before later stages; thresholds are fixed.")
