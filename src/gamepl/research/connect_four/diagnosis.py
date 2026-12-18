"""Read saved teachers and validation states; never optimize or overwrite weights."""

import csv
import math
import re

import torch

from gamepl.games.connect_four import board_text, drop_disc, finished, legal_moves, parse_board, winning_moves
from gamepl.players.connect_four_neural import NeuralPlayer
from gamepl.players.connect_four_players import Environment, TacticalPlayer
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, read_json, run_folder, source_hash, stage, write_json, write_table,
)


def inspect_archived_stage(folder):
    """Check content hashes while allowing new diagnostic source to inspect old artifacts."""
    record = read_json(folder / "stage_complete.json")
    for name, expected in record["files"].items():
        if file_hash(folder / name) != expected:
            raise ValueError(f"Archived output changed: {folder / name}")
    return record


def decision_diagnosis(board, scores):
    if len(scores) != 7 or not all(math.isfinite(score) for score in scores):
        raise ValueError("Teacher returned invalid or non-finite action scores.")
    moves = legal_moves(board)
    chosen = max(moves, key=lambda move: scores[move])
    wins = winning_moves(board)
    safe = [move for move in moves if finished(drop_disc(board, move)) or
            not winning_moves(drop_disc(board, move), -1)]
    return {"chosen": chosen, "wins": sorted(wins), "safe": safe,
            "missed_win": bool(wins) and chosen not in wins,
            "unsafe_move": bool(safe) and len(safe) < len(moves) and chosen not in safe,
            "winning_score_margin": max(scores[move] for move in wins) - scores[chosen] if wins else None,
            "raw_illegal": max(range(7), key=lambda move: scores[move]) not in moves}


def diagnose(arguments):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", arguments.label):
        raise ValueError("Use letters, numbers, underscores and hyphens in the diagnostic label.")
    root = run_folder(arguments.run)
    plan = read_json(root / "run_settings.json")
    pool = root / "position_pool"
    pool_record = inspect_archived_stage(pool)
    with (pool / "validation_boards.csv").open(newline="") as stream:
        validation = [parse_board(row["Board"]) for row in csv.DictReader(stream)]
    if not validation:
        raise ValueError("The validation benchmark is empty.")
    inputs = {"validation_sha256": file_hash(pool / "validation_boards.csv"),
              "device_request": arguments.device, "teachers": {}}
    for seed in plan["teacher_seeds"]:
        training = stage(root, seed, "train")
        inspect_archived_stage(training)
        inputs["teachers"][str(seed)] = file_hash(training / "trained_neural_policy.pt")
    folder = root / "diagnostics" / arguments.label
    if not begin(folder, inputs):
        print(f"Saved diagnosis: {folder / 'diagnosis.md'}")
        return
    torch.set_num_threads(1)
    report = {"archived_source": plan["source_sha256"], "diagnostic_source": source_hash(),
              "archived_pool_source": pool_record["source_sha256"],
              "scope": "Saved inference weights and validation states only; no optimizer, retraining, final test inspection, or weight modification.",
              "teachers": {}}
    summary_rows, score_rows = [], []
    lines = ["# Saved teacher diagnosis", "", report["scope"], "",
             "Archived artifact hashes are checked independently of the new diagnostic source. "
             "CPU inference is the default; near-tie choices may differ slightly from the original MPS run.", ""]
    for seed in plan["teacher_seeds"]:
        checkpoint = stage(root, seed, "train") / "trained_neural_policy.pt"
        player = NeuralPlayer.load(checkpoint, arguments.device)
        counts = {"win_opportunities": 0, "missed_wins": 0, "safety_opportunities": 0,
                  "unsafe_moves": 0, "raw_illegal_choices": 0, "missed_wins_with_near_tied_scores": 0,
                  "winning_transition_checks": 0, "winning_transition_failures": 0}
        histogram = [0] * 7
        examples = []
        minimum, maximum = float("inf"), float("-inf")
        for board in validation:
            with torch.no_grad():
                values = torch.tensor(board, dtype=torch.float32, device=player.device)
                scores = [float(score) for score in player.network(values).detach().cpu().tolist()]
            result = decision_diagnosis(board, scores)
            chosen = result["chosen"]
            histogram[chosen] += 1
            moves = legal_moves(board)
            minimum = min(minimum, *(scores[move] for move in moves))
            maximum = max(maximum, *(scores[move] for move in moves))
            counts["win_opportunities"] += bool(result["wins"])
            counts["missed_wins"] += result["missed_win"]
            counts["safety_opportunities"] += bool(result["safe"]) and len(result["safe"]) < len(moves)
            counts["unsafe_moves"] += result["unsafe_move"]
            counts["raw_illegal_choices"] += result["raw_illegal"]
            if result["missed_win"] and abs(result["winning_score_margin"]) <= 1e-5:
                counts["missed_wins_with_near_tied_scores"] += 1
            # An immediate winning action must produce learner reward +1 and end the episode.
            for move in result["wins"]:
                environment = Environment(TacticalPlayer())
                environment.reset(board=board)
                _, reward, done = environment.step(move)
                counts["winning_transition_checks"] += 1
                counts["winning_transition_failures"] += not (reward == 1 and done)
            score_rows.append({"Teacher seed": seed, "Board": board_text(board), "Chosen column": chosen + 1,
                               "Winning columns": " ".join(str(move + 1) for move in result["wins"]),
                               "Safe columns": " ".join(str(move + 1) for move in result["safe"]),
                               "Missed immediate win": result["missed_win"],
                               "Allowed avoidable immediate loss": result["unsafe_move"],
                               "Best winning score minus chosen score": result["winning_score_margin"],
                               **{f"Column {move + 1} score": scores[move] for move in range(7)}})
            if (result["missed_win"] or result["unsafe_move"]) and len(examples) < 10:
                examples.append({"board": board_text(board), "chosen_column": chosen + 1,
                                 "winning_columns": [move + 1 for move in result["wins"]],
                                 "safe_columns": [move + 1 for move in result["safe"]], "scores": scores,
                                 "winning_score_margin": result["winning_score_margin"]})
        result = {**counts, "legal_score_minimum": minimum, "legal_score_maximum": maximum,
                  "chosen_column_counts": histogram, "examples": examples, "device": str(player.device)}
        report["teachers"][str(seed)] = result
        summary_rows.append({"Teacher seed": seed, "Validation boards": len(validation),
                             "Missed wins": counts["missed_wins"], "Win opportunities": counts["win_opportunities"],
                             "Unsafe moves": counts["unsafe_moves"], "Safety opportunities": counts["safety_opportunities"],
                             "Near-tie missed wins": counts["missed_wins_with_near_tied_scores"],
                             "Winning reward checks": counts["winning_transition_checks"],
                             "Winning reward failures": counts["winning_transition_failures"],
                             "Lowest legal score": minimum, "Highest legal score": maximum})
        lines += [f"## Teacher {seed}", "",
                  f"- Missed wins: {counts['missed_wins']}/{counts['win_opportunities']}",
                  f"- Unsafe moves: {counts['unsafe_moves']}/{counts['safety_opportunities']}",
                  f"- Near-tied missed wins (score gap <= 0.00001): {counts['missed_wins_with_near_tied_scores']}",
                  f"- Immediate-winning transition failures: {counts['winning_transition_failures']}/{counts['winning_transition_checks']}",
                  f"- Legal score range: {minimum:.6f} to {maximum:.6f}",
                  f"- Chosen-column counts, left to right: {histogram}", ""]
        for example in examples[:5]:
            lines += ["```text", example["board"].replace(" / ", "\n"), "```", "",
                      f"Chooses column {example['chosen_column']}; winning columns {example['winning_columns']}; safe columns {example['safe_columns']}.", "",
                      "| Column | Network score |", "|---|---:|"]
            lines += [f"| {move + 1} | {score:.6f} |" for move, score in enumerate(example["scores"])]
            lines.append("")
        print(f"Teacher {seed}: inspected {len(validation):,} validation decisions; reward failures {counts['winning_transition_failures']}.", flush=True)
    lines += ["## Interpretation limits", "",
              "Immediate terminal winning moves have a direct reward target of +1. Larger competing scores or low winning scores "
              "can indicate value calibration/ranking problems, but these observations alone do not establish their training cause. "
              "A near tie is different from a large score gap. A winning-transition failure indicates a rule/reward issue that must "
              "be fixed before another training run. Zero failures checks these transitions only, not the entire training algorithm.", ""]
    write_json(folder / "diagnostic_details.json", report)
    write_table(folder / "teacher_summary.csv", summary_rows)
    write_table(folder / "validation_action_scores.csv", score_rows)
    (folder / "diagnosis.md").write_text("\n".join(lines))
    finish(folder)
    print(f"Saved diagnosis: {folder / 'diagnosis.md'}")
