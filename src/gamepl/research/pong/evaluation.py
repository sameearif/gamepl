"""Paired closed-loop matches and incoming-shot tests, with fixed readiness gates."""

from dataclasses import asdict
import json
import random

import numpy as np
import torch

from gamepl.games.pong import HEIGHT, PADDLE_HALF, State, mirror, reference_action, serve, step
from gamepl.players.pong_players import NeuralPlayer, ProgramPlayer, features, program_scores, reactive_action
from gamepl.research.pong.data import return_trial
from gamepl.research.pong.learning import METHODS, scores


def random_player(seed):
    rng, ticks, action = random.Random(seed), 0, 0
    def choose(state):
        nonlocal ticks, action
        if ticks % 8 == 0:
            action = rng.choice((-1, 0, 1))
        ticks += 1
        return action
    return choose


def match(player, opponent, seed, seat, plan):
    rng = random.Random(seed)
    if opponent == "random":
        rival = random_player(seed + 1)
    else:
        rival = reference_action if opponent == "predictive" else reactive_action
    state = serve(rng.randrange(2**32))
    if seat == "right":
        state = mirror(state)
    own, other, hits, serves, trace = 0, 0, 0, 1, []
    for tick in range(plan["match_ticks"]):
        own_view = state if seat == "left" else mirror(state)
        opponent_view = mirror(state) if seat == "left" else state
        action, rival_action = int(player(own_view)), int(rival(opponent_view))
        if action not in (-1, 0, 1) or rival_action not in (-1, 0, 1):
            return {"outcome": "illegal", "own_points": own, "opponent_points": other, "ticks": tick, "returns": hits}
        before = state.left_hits if seat == "left" else state.right_hits
        state = step(state, action if seat == "left" else rival_action, rival_action if seat == "left" else action)
        after = state.left_hits if seat == "left" else state.right_hits
        hits += after - before
        if not (PADDLE_HALF - 1e-9 <= state.left <= HEIGHT - PADDLE_HALF + 1e-9
                and PADDLE_HALF - 1e-9 <= state.right <= HEIGHT - PADDLE_HALF + 1e-9):
            raise ValueError("Paddle escaped arena during evaluation.")
        if tick % 30 == 0:
            trace.append({"tick": tick, "state": asdict(state), "controlled_action": action})
        if state.point:
            won = state.point == (1 if seat == "left" else -1)
            own += won
            other += not won
            if max(own, other) >= plan["points_to_win"]:
                return {"outcome": "win" if own > other else "loss", "own_points": own, "opponent_points": other,
                        "ticks": tick + 1, "returns": hits, "serves": serves, "trace": trace}
            serves += 1
            state = serve(rng.randrange(2**32))
            if seat == "right":
                state = mirror(state)
    return {"outcome": "timeout", "own_points": own, "opponent_points": other, "ticks": plan["match_ticks"],
            "returns": hits, "serves": serves, "trace": trace}


def evaluate(root, folder, plan, split):
    torch.set_num_threads(2)
    data = np.load(root / "00_benchmark/decisions.npz")
    selected = data["split"] == split
    x, labels = data["x"][selected], data["labels"][selected]
    bank = json.loads((root / f"00_benchmark/{split}_incoming.json").read_text())
    incoming = {key: [State(**s) for s in values] for key, values in bank.items()}
    summaries, match_records, counterexamples, incoming_records = [], [], [], []
    controllers = []
    for seed in plan["teacher_seeds"]:
        base = root / f"teacher_seed_{seed}"
        neural = NeuralPlayer.load(base / "01_teacher/policy.pt")
        teacher_actions = scores(neural.network, x).argmax(axis=1)
        controllers.append((seed, "neural_teacher", neural, teacher_actions, teacher_actions))
        for method in METHODS:
            player = ProgramPlayer.load(base / f"02_programs/{method}/selected_program.json")
            actions = program_scores(player.program, x).argmax(axis=1)
            controllers.append((seed, method, player, actions, teacher_actions))
    controllers.extend([("reference", "predictive_reference", reference_action, labels, labels),
                        ("reference", "reactive_reference", reactive_action, None, labels)])
    seedbase = plan["validation_match_seed"] if split == "validation" else plan["test_match_seed"]
    for seed, name, player, actions, teacher_actions in controllers:
        record = {"seed": seed, "policy": name, "decision_states": len(x)}
        if actions is not None:
            record["reference_agreement"] = float((actions == labels).mean())
            record["teacher_agreement"] = float((actions == teacher_actions).mean())
        for kind, states in incoming.items():
            outcomes = []
            for i, state in enumerate(states):
                result = return_trial(state, player)
                outcomes.append(result["outcome"])
                incoming_records.append({"seed": seed, "policy": name, "kind": kind, "case": i, **result})
                if result["outcome"] != "returned" and sum(c["seed"] == seed and c["policy"] == name for c in counterexamples) < 5:
                    counterexamples.append({"seed": seed, "policy": name, "kind": kind, "case": i,
                                            "initial": asdict(state), "result": result})
            record[f"{kind}_returns"] = outcomes.count("returned")
            record[f"{kind}_cases"] = len(states)
            record[f"{kind}_return_rate"] = outcomes.count("returned") / len(states)
            record[f"{kind}_illegal"] = outcomes.count("illegal")
        matchups = {}
        for opponent in ("random", "reactive", "predictive"):
            games = []
            for i in range(plan["matches_per_opponent"]):
                game_seed = seedbase + i * 104729
                controlled = player
                result = match(controlled, opponent, game_seed, "left" if i % 2 == 0 else "right", plan)
                games.append(result)
                trace = result.pop("trace", [])
                match_records.append({"seed": seed, "policy": name, "opponent": opponent, "game": i,
                                      "game_seed": game_seed, "seat": "left" if i % 2 == 0 else "right", **result,
                                      "trace": trace if i == 0 else []})
            matchups[opponent] = {"games": len(games), **{k: sum(g["outcome"] == k for g in games)
                                        for k in ("win", "loss", "timeout", "illegal")},
                                 "own_points": sum(g["own_points"] for g in games),
                                 "opponent_points": sum(g["opponent_points"] for g in games)}
        record["matchups"] = matchups
        summaries.append(record)
        print(f"{split} Pong {seed}/{name}: normal {record['normal_returns']}/{record['normal_cases']}, "
              f"stress {record['stress_returns']}/{record['stress_cases']}, random wins {matchups['random']['win']}/{matchups['random']['games']}.", flush=True)
    required = [r for r in summaries if r["policy"] in ("neural_teacher", "trajectory_tree", "squared_ensemble", "ranking_ensemble")]
    failures = []
    for r in required:
        checks = {"normal_return": r["normal_return_rate"] >= plan["min_return_rate"],
                  "stress_return": r["stress_return_rate"] >= plan["min_stress_return_rate"],
                  "random_match_wins": r["matchups"]["random"]["win"] / plan["matches_per_opponent"] >= plan["min_random_win_rate"],
                  "fidelity": r["reference_agreement"] >= plan["min_neural_fidelity"] if r["policy"] == "neural_teacher"
                              else r["teacher_agreement"] >= plan["min_program_fidelity"],
                  "legal": not (r["normal_illegal"] or r["stress_illegal"] or any(m["illegal"] for m in r["matchups"].values()))}
        if not all(checks.values()):
            failures.append({"seed": r["seed"], "policy": r["policy"], "checks": checks})
    for name, value in (("summary.json", summaries), ("matches.json", match_records),
                        ("incoming_results.json", incoming_records), ("counterexamples.json", counterexamples),
                        ("gate.json", {"passed": not failures, "split": split, "failures": failures,
                         "scope": "supervised kinematic-feature Pong control with reference-feasible shots and weak-opponent match gate"})):
        (folder / name).write_text(json.dumps(value, indent=2) + "\n")
    if failures:
        raise ValueError(f"Pong {split} readiness gate failed; preserve results, do not inspect later stages or lower thresholds.")
