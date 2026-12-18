"""Paired search and greedy controls; reference tables are evaluation-only."""

from dataclasses import asdict
import json
from time import perf_counter

import numpy as np
import torch

from gamepl.games.sokoban import State, legal_moves, solved, step
from gamepl.players.sokoban_neural import NeuralPlayer
from gamepl.players.sokoban_planner import NeuralHeuristic, ProgramHeuristic, plan, program_values, zero_heuristic
from gamepl.research.sokoban.data import load_levels
from gamepl.research.sokoban.planning_learning import METHODS, predictions
from gamepl.research.sokoban.solver import distances


def greedy(level, initial, choose, horizon):
    state, seen, actions = initial, set(), []
    for _ in range(horizon):
        if solved(level, state):
            return "solved", actions, state
        if state in seen:
            return "loop", actions, state
        seen.add(state)
        if not legal_moves(level, state):
            return "deadlock", actions, state
        action = int(choose(level, state))
        following = step(level, state, action)
        if following is None:
            return "illegal", actions, state
        actions.append(action)
        state = following
    return ("solved" if solved(level, state) else "timeout"), actions, state


def greedy_value(heuristic):
    def choose(level, state):
        actions = legal_moves(level, state)
        next_states = [step(level, state, a) for a in actions]
        return actions[int(np.argmin(heuristic(level, next_states)))]
    return choose


def validate_solution(level, initial, actions, optimal_distance):
    state, seen = initial, {initial}
    for action in actions:
        state = step(level, state, action)
        if state is None or state in seen:
            raise ValueError("Planner produced an illegal action or repeated state.")
        seen.add(state)
    if not solved(level, state) or len(actions) < optimal_distance:
        raise ValueError("Planner failed independent solution replay.")


def evaluate(root, folder, settings, split, baseline):
    torch.set_num_threads(2)
    levels = load_levels(root / "00_benchmark/levels.json")
    cases = [c for c in json.loads((root / "00_benchmark/cases.json").read_text()) if c["split"] == split]
    heuristics, original = {}, {}
    for seed in settings["teacher_seeds"]:
        base = root / f"teacher_seed_{seed}"
        heuristics[(seed, "neural_search")] = NeuralHeuristic.load(base / "01_teacher/policy.pt")
        for method in METHODS:
            heuristics[(seed, method)] = ProgramHeuristic.load(base / f"02_programs/{method}/selected_program.json")
        original[seed] = NeuralPlayer.load(baseline / f"teacher_seed_{seed}/01_teacher/policy.pt")
    all_records = []
    for i, case in enumerate(cases):
        level = levels[case["level"]]
        initial = State(case["player"], tuple(case["boxes"]))
        table = distances(level)
        optimal = table[initial]
        if optimal != case["distance"]:
            raise ValueError("Frozen case distance differs from reference.")
        controls = [("reference", "uniform_cost", zero_heuristic)] + [(s, n, h) for (s, n), h in heuristics.items()]
        teacher_first = {}
        for seed, name, heuristic in controls:
            start = perf_counter()
            result = plan(level, initial, heuristic, settings["search_budget"])
            elapsed = perf_counter() - start
            if result.outcome == "solved":
                validate_solution(level, initial, result.actions, optimal)
                if name == "uniform_cost" and len(result.actions) != optimal:
                    raise ValueError("Uniform-cost search is not shortest-path correct.")
            if name == "neural_search":
                teacher_first[seed] = result.actions[0] if result.actions else None
            record = {"case": i, "level": case["level"], "seed": seed, "policy": name,
                      **asdict(result), "seconds": elapsed, "optimal_steps": optimal,
                      "steps": len(result.actions) if result.outcome == "solved" else None,
                      "excess_steps": len(result.actions) - optimal if result.outcome == "solved" else None}
            if seed != "reference" and name != "neural_search":
                record["same_first_action_as_neural"] = bool(result.actions and result.actions[0] == teacher_first[seed])
            all_records.append(record)
        for seed in settings["teacher_seeds"]:
            for name, choose in (("new_neural_greedy", greedy_value(heuristics[seed, "neural_search"])),
                                 ("original_neural_greedy", original[seed])):
                outcome, actions, final = greedy(level, initial, choose, settings["greedy_horizon"])
                if outcome != "solved" and final not in table:
                    outcome = "deadlock"
                all_records.append({"case": i, "level": case["level"], "seed": seed, "policy": name,
                                    "outcome": outcome, "actions": actions, "optimal_steps": optimal,
                                    "steps": len(actions) if outcome == "solved" else None,
                                    "excess_steps": len(actions) - optimal if outcome == "solved" else None})
        if (i + 1) % 25 == 0 or i == len(cases) - 1:
            print(f"{split}: evaluated {i + 1}/{len(cases)} paired planning cases.", flush=True)
    summaries = []
    for seed, name in dict.fromkeys((r["seed"], r["policy"]) for r in all_records):
        records = [r for r in all_records if r["seed"] == seed and r["policy"] == name]
        successes = [r for r in records if r["outcome"] == "solved"]
        summary = {"seed": seed, "policy": name, "cases": len(records), "solved": len(successes),
                   "solve_rate": len(successes) / len(records),
                   "failures": {outcome: sum(r["outcome"] == outcome for r in records)
                                for outcome in ("budget", "exhausted", "loop", "deadlock", "timeout", "illegal")},
                   "mean_excess_steps": float(np.mean([r["excess_steps"] for r in successes])) if successes else None,
                   "per_layout_solved": {level: sum(r["outcome"] == "solved" and r["level"] == level for r in records)
                                         for level in sorted({r["level"] for r in records})}}
        if "expanded" in records[0]:
            summary.update({"median_expanded": float(np.median([r["expanded"] for r in records])),
                            "mean_expanded": float(np.mean([r["expanded"] for r in records])),
                            "max_expanded": max(r["expanded"] for r in records),
                            "mean_scored": float(np.mean([r["scored"] for r in records])),
                            "mean_seconds": float(np.mean([r["seconds"] for r in records]))})
        if "same_first_action_as_neural" in records[0]:
            summary["neural_plan_first_action_agreement"] = float(np.mean([r["same_first_action_as_neural"] for r in records]))
        summaries.append(summary)
    (folder / "case_results.json").write_text(json.dumps(all_records, indent=2) + "\n")
    (folder / "summary.json").write_text(json.dumps(summaries, indent=2) + "\n")
    required = [s for s in summaries if s["policy"] in ("uniform_cost", "neural_search", *METHODS)]
    passed = all(s["solve_rate"] >= settings["minimum_solve_rate"] and not s["failures"]["illegal"] for s in required)
    (folder / "gate.json").write_text(json.dumps({"passed": passed, "split": split,
        "threshold": settings["minimum_solve_rate"], "required": "uniform-cost, every neural search and every selected program search",
        "scope": "bounded two-box planning with explicit graph search; not greedy neural competence"}, indent=2) + "\n")
    if not passed:
        raise ValueError(f"{split} planning gate failed. Preserve results and inspect before proceeding.")
    # Value fidelity is independent of successful search; do not equate the two.
    data = np.load(root / "00_benchmark/examples.npz")
    mask = data["split"] == split
    metrics = []
    for seed in settings["teacher_seeds"]:
        teacher = heuristics[seed, "neural_search"]
        values = predictions(teacher.network, data["boards"][mask])
        metrics.append({"seed": seed, "policy": "neural_search", "reference_mae_steps": float(np.abs(values - data["target"][mask]).mean() * 32)})
        for method in METHODS:
            player = heuristics[seed, method]
            key = "boards" if player.program["input"] == "board" else "geometry"
            output = program_values(player.program, data[key][mask])
            metrics.append({"seed": seed, "policy": method, "teacher_mae_steps": float(np.abs(output - values).mean() * 32),
                            "reference_mae_steps": float(np.abs(output - data["target"][mask]).mean() * 32)})
    (folder / "value_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
