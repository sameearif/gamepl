"""Certified endgame guarantees and unshielded learned play are separate results."""

from dataclasses import asdict
import json
import random

import numpy as np
import torch

from gamepl.games.chess import State, apply_unchecked, from_id, legal_moves, terminal, to_fen
from gamepl.players.chess_players import NeuralValue, ProgramValue, choose, program_values
from gamepl.research.chess.learning import METHODS


def rollout(initial, model, table, mode, opponent, seed, budget):
    state, history, counts, trace, errors, nonprogress = initial, [initial], {initial: 1}, [], 0, 0
    rng = random.Random(seed)
    certified_choices = []
    for ply in range(budget + 1):
        outcome = terminal(state)
        if outcome:
            return {"outcome": outcome, "plies": ply, "moves": trace, "progress_violations": errors,
                    "unshielded_nonprogress_white_moves": nonprogress,
                    "certificate_eligible_counts": certified_choices}
        if counts[state] >= 5 or ply >= 150:
            outcome = "automatic_draw"
            break
        if state.turn == 1 and (counts[state] >= 3 or ply >= 100):
            outcome = "defender_draw_claim"
            break
        if ply == budget:
            outcome = "budget"
            break
        if state.turn == 1:
            move = table.optimal_moves(state)[0] if opponent == "optimal" else rng.choice(legal_moves(state))
        elif mode == "reference":
            move = table.optimal_moves(state)[0]
        elif mode == "random":
            move = rng.choice(legal_moves(state))
        else:
            if mode == "certified":
                certified_choices.append(len(table.optimal_moves(state)))
            move = choose(model, state, table=table if mode == "certified" else None,
                          certified=mode == "certified", history=history)
        if move not in legal_moves(state):
            outcome = "illegal"
            break
        child = apply_unchecked(state, move)
        before, after = table.distance(state), table.distance(child)
        if state.turn == 0:
            violation = before is not None and after != before - 1
            nonprogress += violation
            if mode == "certified":
                errors += violation
        trace.append({"piece": move.piece, "destination": move.destination})
        state = child
        history.append(state)
        counts[state] = counts.get(state, 0) + 1
    return {"outcome": outcome, "plies": len(trace), "moves": trace, "progress_violations": errors,
            "unshielded_nonprogress_white_moves": nonprogress, "final_fen": to_fen(state),
            "certificate_eligible_counts": certified_choices}


def evaluate(root, folder, plan, table, split):
    torch.set_num_threads(2)
    data = np.load(root / "00_data/examples.npz")
    mask = data["split"] == split
    cases = [c for c in json.loads((root / "00_data/cases.json").read_text()) if c["split"] == split]
    tactical = [from_id(int(i)) for i in data["ids"][mask] if table.dtm[i] == 1]
    metrics, summaries, traces, examples = [], [], [], []
    for seed in plan["teacher_seeds"]:
        teacher_first_moves = {}
        base = root / f"teacher_seed_{seed}"
        teacher = NeuralValue.load(base / "01_teacher/policy.pt")
        teacher_output = teacher.batch(data["x"][mask])
        controllers = {"neural_teacher": teacher}
        for method in METHODS:
            controllers[method] = ProgramValue.load(base / f"02_programs/{method}/selected_program.json")
        for name, model in controllers.items():
            output = model.batch(data["x"][mask])
            immediate = sum(terminal(apply_unchecked(s, choose(model, s))) == "checkmate" for s in tactical)
            metrics.append({"seed": seed, "policy": name, "state_groups": len(output),
                            "teacher_mae_plies": float(np.abs(output - teacher_output).mean() * 32),
                            "reference_mae_plies": float(np.abs(output - data["target"][mask]).mean() * 32),
                            "mate_in_one_correct": immediate, "mate_in_one_cases": len(tactical),
                            "tactical_note": "Exact terminal recognition is part of the common wrapper, not learned mate knowledge."})
            for mode in ("unshielded", "certified"):
                for opponent in ("optimal", "random"):
                    records, agreements = [], []
                    for j, case in enumerate(cases):
                        initial = State(**case["state"])
                        result = rollout(initial, model, table, mode, opponent, plan["rollout_seed"] + j, plan["ply_budget"])
                        if mode == "certified" and (result["outcome"] != "checkmate" or result["progress_violations"]
                            or (opponent == "optimal" and result["plies"] != case["dtm"])):
                            raise ValueError("Exact certification failed its mate-distance guarantee.")
                        records.append(result)
                        first = result["moves"][0] if result["moves"] else None
                        key = mode, opponent, j
                        if name == "neural_teacher":
                            teacher_first_moves[key] = first
                        else:
                            agreements.append(first == teacher_first_moves[key])
                        traces.append({"seed": seed, "policy": name, "mode": mode, "opponent": opponent,
                                       "case": j, "initial_fen": to_fen(initial), "initial_dtm": case["dtm"], **result})
                        if mode == "unshielded" and result["outcome"] != "checkmate" and sum(e["seed"] == seed and e["policy"] == name for e in examples) < 3:
                            examples.append(traces[-1])
                    summaries.append({"seed": seed, "policy": name, "mode": mode, "opponent": opponent,
                        "cases": len(records), "checkmates": sum(r["outcome"] == "checkmate" for r in records),
                        "illegal": sum(r["outcome"] == "illegal" for r in records),
                        "progress_violations": sum(r["progress_violations"] for r in records),
                        "outcomes": {o: sum(r["outcome"] == o for r in records) for o in sorted({r["outcome"] for r in records})},
                        "first_move_teacher_agreement": float(np.mean(agreements)) if agreements else 1.,
                        "certificate_singleton_decisions": sum(c == 1 for r in records for c in r["certificate_eligible_counts"]),
                        "certificate_tie_decisions": sum(c > 1 for r in records for c in r["certificate_eligible_counts"]),
                        "mean_plies": float(np.mean([r["plies"] for r in records]))})
                print(f"{split} KRK {seed}/{name}/{mode}: "
                      f"{summaries[-2]['checkmates']}/{len(cases)} mates vs optimal; {summaries[-1]['checkmates']}/{len(cases)} vs random.", flush=True)
    for mode in ("reference", "random"):
        for opponent in ("optimal", "random"):
            results = [rollout(State(**c["state"]), None, table, mode, opponent, plan["rollout_seed"] + i, plan["ply_budget"]) for i, c in enumerate(cases)]
            summaries.append({"seed": "reference", "policy": mode, "mode": mode, "opponent": opponent,
                "cases": len(results), "checkmates": sum(r["outcome"] == "checkmate" for r in results),
                "illegal": sum(r["outcome"] == "illegal" for r in results), "progress_violations": 0,
                "outcomes": {o: sum(r["outcome"] == o for r in results) for o in sorted({r["outcome"] for r in results})},
                "mean_plies": float(np.mean([r["plies"] for r in results]))})
    passed = (all(s["checkmates"] == s["cases"] and not s["illegal"] and not s["progress_violations"]
                  for s in summaries if s["mode"] == "certified")
              and all(m["mate_in_one_cases"] > 0 and m["mate_in_one_correct"] == m["mate_in_one_cases"] for m in metrics))
    for name, obj in (("state_metrics.json", metrics), ("rollout_summary.json", summaries), ("game_traces.json", traces),
                      ("counterexamples.json", examples), ("gate.json", {"passed": passed, "split": split,
                       "scope": "certified KRK conversion plus exact terminal handling; not strong oracle-free Chess",
                       "oracle_contribution": "The runtime tablebase restricts certified candidates; success follows from this safeguard."})):
        (folder / name).write_text(json.dumps(obj, indent=2) + "\n")
    if not passed:
        raise ValueError("KRK certified or terminal-handling gate failed. Preserve diagnostics and stop.")
