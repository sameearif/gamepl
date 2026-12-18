"""A predeclared teacher gate using validation states, never final test states."""

import csv

from gamepl.games.connect_four import parse_board
from gamepl.players.connect_four_neural import NeuralPlayer
from gamepl.players.connect_four_players import RandomPlayer, VariedSearchPlayer, VariedTacticalPlayer
from gamepl.research.connect_four.evaluation import matches
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, load_plan, read_json, require, run_folder, stage, write_json, write_table,
)
from gamepl.research.connect_four.verification import check_player


def screening_reasons(checks, constructed, games, total_games, thresholds):
    rates, reasons = {}, []
    for name, limit in [("take_immediate_win", thresholds["max_missed_win_rate"]),
                        ("avoid_immediate_loss", thresholds["max_unsafe_rate"])]:
        result = checks[name]
        rates[name] = result["violations"] / result["eligible"] if result["eligible"] else None
        if rates[name] is None or rates[name] > limit:
            reasons.append(f"Validation {name.replace('_', ' ')} violation rate exceeds {limit:.0%} or has no eligible states.")
    if games["random"]["wins"] / total_games < thresholds["min_random_win_rate"]:
        reasons.append("Random-opponent win rate is below the predeclared minimum.")
    if checks["legality"]["violations"]:
        reasons.append("Validation legality check failed.")
    for name, result in constructed.items():
        if result["violations"] > thresholds["constructed_tactical_violations"]:
            reasons.append(f"Constructed-case {name.replace('_', ' ')} check failed.")
    return rates, reasons


def reference_games(player, plan):
    opponents = {
        "random": RandomPlayer(plan["evaluation_seed"] + 100),
        "randomized_tactical": VariedTacticalPlayer(plan["evaluation_seed"] + 101),
        "randomized_search": VariedSearchPlayer(plan["evaluation_seed"] + 102,
                                               depth=plan["search_depth"], exploration=0),
    }
    return {name: matches(player, rival, plan["games"]) for name, rival in opponents.items()}


def ensure_quality(root, seed, plan):
    if not plan.get("prepared_benchmark"):
        return
    folder = require(stage(root, seed, "quality"))
    if not read_json(folder / "quality_results.json")["passed"]:
        raise ValueError(f"Teacher {seed} did not pass the suitability gate. Review teacher_quality.md before extraction.")


def quality(arguments):
    root, plan = load_plan(arguments.run)
    if not plan.get("prepared_benchmark"):
        raise ValueError("The quality gate belongs to a prepared --profile varied experiment.")
    pool = require(root / "position_pool")
    with (pool / "validation_boards.csv").open(newline="") as stream:
        validation = [parse_board(row["Board"]) for row in csv.DictReader(stream)]
    with (pool / "constructed_tactical_cases.csv").open(newline="") as stream:
        cases = [parse_board(row["Board"]) for row in csv.DictReader(stream)]
    failures = []
    for seed in plan["teacher_seeds"]:
        checkpoint = require(stage(root, seed, "train")) / "trained_neural_policy.pt"
        folder = stage(root, seed, "quality")
        settings = {"teacher": file_hash(checkpoint), "benchmark": file_hash(pool / "stage_complete.json"),
                    "thresholds": plan["quality_thresholds"], "evaluation_seed": plan["evaluation_seed"] + 100}
        if begin(folder, settings):
            teacher = NeuralPlayer.load(checkpoint, plan["device"])
            checks = check_player(teacher, validation)
            constructed = check_player(teacher, cases)
            games = reference_games(teacher, plan)
            thresholds = plan["quality_thresholds"]
            rates, reasons = screening_reasons(checks, constructed, games, plan["games"], thresholds)
            result = {"passed": not reasons, "reasons": reasons, "validation_checks": checks,
                      "constructed_checks": constructed, "games": games,
                      "validation_rates": rates, "thresholds": thresholds,
                      "scope": "Validation-only suitability gate; constructed cases are coverage diagnostics; not a guarantee of strong play."}
            baseline_folder = stage(run_folder(plan["baseline_run"]), seed, "train")
            baseline_checkpoint = baseline_folder / "trained_neural_policy.pt"
            if baseline_checkpoint.is_file():
                original_record = read_json(baseline_folder / "stage_complete.json")
                original_hash = original_record["files"]["trained_neural_policy.pt"]
                if file_hash(baseline_checkpoint) != original_hash:
                    raise ValueError("Baseline teacher weights changed.")
                baseline_teacher = NeuralPlayer.load(baseline_checkpoint, plan["device"])
                result["baseline_teacher"] = {
                    "checkpoint_sha256": original_hash, "validation_checks": check_player(baseline_teacher, validation),
                    "constructed_checks": check_player(baseline_teacher, cases), "games": reference_games(baseline_teacher, plan)}
            comparison = []
            for title, data in [("New varied teacher", result), ("Original teacher", result.get("baseline_teacher"))]:
                if data is None:
                    continue
                win_check = data["validation_checks"]["take_immediate_win"]
                safe_check = data["validation_checks"]["avoid_immediate_loss"]
                comparison.append({"Teacher": title, "Missed wins": win_check["violations"],
                                   "Winning opportunities": win_check["eligible"],
                                   "Avoidable immediate losses": safe_check["violations"],
                                   "Safety opportunities": safe_check["eligible"],
                                   "Random wins": data["games"]["random"]["wins"],
                                   "Randomized search losses": data["games"]["randomized_search"]["losses"]})
            write_json(folder / "quality_results.json", result)
            write_table(folder / "baseline_teacher_comparison.csv", comparison)
            write_table(folder / "teacher_games.csv", [{"Opponent": name, **counts} for name, counts in games.items()])
            lines = [f"# Teacher {seed}: {'PASS' if result['passed'] else 'NEEDS ATTENTION'}", "",
                     "Gate uses validation boards and fresh games, not final test boards. "
                     "Thresholds are screening criteria, not statistical proof of strong play.", ""]
            for name, rate in rates.items():
                lines.append(f"- {name.replace('_', ' ').title()} violation rate: {rate:.1%}" if rate is not None else f"- {name}: no eligible boards")
            lines += [f"- Random-opponent wins: {games['random']['wins']}/{plan['games']}", "",
                      "Constructed cases exercise both immediate wins and blocks; their results are recorded separately.", ""]
            lines += ["- " + reason for reason in reasons]
            lines += ["", "The original teacher, when available, is evaluated on the same new validation boards and games "
                      "in baseline_teacher_comparison.csv. This is a paired fresh-benchmark comparison, not a comparison "
                      "between rates from different state distributions."]
            lines += ["", "If the gate fails, stop before collecting labels or extracting policies. "
                      "Keep these results; design a separately named experiment instead of tuning the held-out test or hiding the failure.", ""]
            (folder / "teacher_quality.md").write_text("\n".join(lines))
            finish(folder)
        result = read_json(folder / "quality_results.json")
        print(f"Teacher {seed}: {'PASS' if result['passed'] else 'NEEDS ATTENTION'}", flush=True)
        if not result["passed"]:
            failures.append(seed)
    if failures:
        raise ValueError(f"Teachers {failures} failed the suitability gate. Reports are saved; stop before collect/extract.")
