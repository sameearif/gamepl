"""Held-out state diagnostics and paired deterministic closed-loop evaluations."""

import json
import random

import numpy as np

from gamepl.games.sokoban import ACTIONS, State, legal_moves, render_ascii, solved, step
from gamepl.players.sokoban_neural import NeuralPlayer
from gamepl.players.sokoban_program import ProgramPlayer, batch_scores
from gamepl.research.sokoban.extraction import METHODS
from gamepl.research.sokoban.solver import distances, optimal_moves
from gamepl.research.sokoban.training import network_scores


def rollout(level, initial, player, table, horizon=128, detect_loops=True):
    state, visited, actions = initial, set(), []
    for _ in range(horizon):
        if solved(level, state):
            return {"outcome": "solved", "steps": len(actions), "optimal_steps": table[initial],
                    "excess_steps": len(actions) - table[initial], "actions": actions}
        if state not in table:
            outcome = "deadlock"
            break
        if detect_loops and state in visited:
            outcome = "loop"
            break
        visited.add(state)
        legal = legal_moves(level, state)
        if not legal:
            outcome = "deadlock"
            break
        action = int(player(level, state))
        if action not in legal:
            outcome = "illegal"
            break
        actions.append(action)
        state = step(level, state, action)
    else:
        outcome = "solved" if solved(level, state) else "timeout"
    result = {"outcome": outcome, "steps": len(actions), "optimal_steps": table.get(initial), "actions": actions}
    if outcome == "solved":
        result["excess_steps"] = len(actions) - table[initial]
    return result


def evaluate(root, folder, data, plan, levels):
    rows = [json.loads(line) for line in (root / "00_benchmark/states.jsonl").read_text().splitlines()]
    cases = json.loads((root / "00_benchmark/rollout_cases.json").read_text())
    # Test data is first scored here, after all teacher and program selections are complete.
    test = data["split"] == "test"
    x, boards, legal, optimal = (data[k][test] for k in ("features", "boards", "legal", "optimal"))
    test_rows = [r for r in rows if r["split"] == "test"]
    test_cases = [r for r in cases if r["split"] == "test"]
    tables = {i: distances(levels[i]) for i in {r["level"] for r in test_rows}}
    decisions, games, counterexamples, traces = [], [], [], []
    for seed in plan["teacher_seeds"]:
        teacher_folder = root / f"teacher_seed_{seed}"
        neural = NeuralPlayer.load(teacher_folder / "01_teacher/policy.pt")
        scores = network_scores(neural.network, x)
        teacher_actions = np.where(legal, scores, -np.inf).argmax(axis=1)
        policies = {"neural_teacher": neural}
        policy_scores = {"neural_teacher": scores}
        for method in METHODS:
            player = ProgramPlayer.load(teacher_folder / f"03_programs/{method}/selected_program.json")
            policies[method] = player
            policy_scores[method] = batch_scores(player.program, x, boards)
        for name, player in policies.items():
            values = policy_scores[name]
            actions = np.where(legal, values, -np.inf).argmax(axis=1)
            raw_actions = values.argmax(axis=1)
            bad = ~optimal[np.arange(len(actions)), actions]
            deadlocks = 0
            for idx, (row, action) in enumerate(zip(test_rows, actions)):
                level = levels[row["level"]]
                state = State(row["player"], tuple(row["boxes"]))
                following = step(level, state, int(action))
                deadlocks += following not in tables[row["level"]]
                if bad[idx] and sum(c["seed"] == seed and c["policy"] == name for c in counterexamples) < 5:
                    counterexamples.append({"seed": seed, "policy": name, "level": row["level"],
                                            "initial": render_ascii(level, state), "chosen_action": ACTIONS[action],
                                            "shortest_distance": row["distance"],
                                            "next_distance": tables[row["level"]].get(following),
                                            "optimal_actions": [ACTIONS[a] for a in optimal_moves(level, state, tables[row["level"]])]})
            decisions.append({"seed": seed, "policy": name, "test_states": len(actions),
                              "teacher_agreement": float((actions == teacher_actions).mean()),
                              "optimal_action_rate": float(1 - bad.mean()),
                              "immediate_deadlocks": deadlocks,
                              "raw_illegal_argmax": int((~legal[np.arange(len(actions)), raw_actions]).sum()),
                              "masked_illegal_actions": 0})
            records = []
            for case in test_cases:
                i = case["level"]
                initial = State(case["player"], tuple(case["boxes"]))
                result = rollout(levels[i], initial, player, tables[i], plan["horizon"])
                records.append({"level": i, **result})
                if len([t for t in traces if t["seed"] == seed and t["policy"] == name]) < 3:
                    traces.append({"seed": seed, "policy": name, "initial": render_ascii(levels[i], initial), **result})
            solved_cases = [r for r in records if r["outcome"] == "solved"]
            games.append({"seed": seed, "policy": name, "cases": len(records),
                          **{outcome: sum(r["outcome"] == outcome for r in records)
                             for outcome in ("solved", "deadlock", "loop", "timeout", "illegal")},
                          "mean_excess_steps_on_solved": float(np.mean([r["excess_steps"] for r in solved_cases])) if solved_cases else None,
                          "per_layout_solved": {i: sum(r["outcome"] == "solved" and r["level"] == i for r in records)
                                                for i in sorted({r["level"] for r in records})}})
            print(f"Evaluated teacher {seed} / {name}: {len(solved_cases)}/{len(records)} held-out puzzles solved.", flush=True)
    baselines = []
    for name in ("exact_solver", "random_legal"):
        records = []
        for index, case in enumerate(test_cases):
            i = case["level"]
            rng = random.Random(plan["rollout_seed"] + index)
            player = ((lambda l, s: optimal_moves(l, s, tables[i])[0]) if name == "exact_solver"
                      else (lambda l, s: rng.choice(legal_moves(l, s))))
            records.append(rollout(levels[i], State(case["player"], tuple(case["boxes"])), player, tables[i], plan["horizon"],
                                   detect_loops=name != "random_legal"))
        baselines.append({"policy": name, "cases": len(records),
                          **{outcome: sum(r["outcome"] == outcome for r in records)
                             for outcome in ("solved", "deadlock", "loop", "timeout", "illegal")}})
    assert baselines[0]["solved"] == len(test_cases), "Reference solver failed an evaluation puzzle."
    for name, obj in (("state_metrics.json", decisions), ("rollout_metrics.json", games),
                      ("reference_results.json", baselines), ("counterexamples.json", counterexamples), ("game_traces.json", traces)):
        (folder / name).write_text(json.dumps(obj, indent=2) + "\n")
    return decisions, games
