"""Exhaustive finite-state diagnostics, counterexamples, and game traces."""

from functools import cache

from gamepl.games.tic_tac_toe import (
    board_text, finished, legal_moves, move_text, place_mark,
)
from gamepl.players.program_player import ProgramPlayer
from gamepl.players.reference_players import PerfectPlayer, move_outcome
from gamepl.research.dataset import reachable_boards
from gamepl.research.environment import TrainingEnvironment
from gamepl.research.evaluation import selected_players
from gamepl.research.extraction import METHODS
from gamepl.research.features import move_features, winning_moves
from gamepl.research.output_files import (
    begin_stage, file_hash, finish_stage, load_plan, read_json, require_stage,
    stage_folder, write_json, write_table,
)

PROPERTY_NAMES = {
    "legality": "Legal move selection",
    "immediate_win": "Taking an available immediate win",
    "immediate_safety": "Avoiding an immediate loss when possible",
    "optimal_outcome": "Preserving the best eventual outcome",
}


def allows_immediate_loss(board, move):
    following = place_mark(board, move)
    return not finished(following) and bool(winning_moves(following, -1))


@cache
def analyze_board(board):
    moves = legal_moves(board)
    values = {move: move_outcome(board, move) for move in moves}
    return {"moves": moves, "values": values, "best": max(values.values()),
            "wins": winning_moves(board, 1),
            "safe": frozenset(move for move in moves if not allows_immediate_loss(board, move))}


def check_player(player, boards=None):
    boards = reachable_boards() if boards is None else boards
    checks = {name: {"eligible_boards": 0, "violations": 0, "counterexamples": []}
              for name in PROPERTY_NAMES}
    for board in boards:
        facts = analyze_board(board)
        chosen = player(board)
        legal = type(chosen) is int and chosen in facts["moves"]
        conditions = {
            "legality": (True, not legal),
            "immediate_win": (bool(facts["wins"]), not legal or chosen not in facts["wins"]),
            "immediate_safety": (bool(facts["safe"]) and len(facts["safe"]) < len(facts["moves"]),
                                 not legal or chosen not in facts["safe"]),
            "optimal_outcome": (True, not legal or facts["values"][chosen] < facts["best"]),
        }
        for name, (eligible, violation) in conditions.items():
            if not eligible:
                continue
            check = checks[name]
            check["eligible_boards"] += 1
            if violation:
                check["violations"] += 1
                if len(check["counterexamples"]) < 5:
                    check["counterexamples"].append({
                        "board": board_text(board), "chosen_move": move_text(chosen),
                        "best_outcome": facts["best"], "chosen_outcome": facts["values"].get(chosen),
                    })
    return checks


def decision_details(player, board):
    facts = analyze_board(board)
    chosen = player(board)
    details = {"board": board_text(board), "chosen_cell": chosen + 1,
               "chosen_move": move_text(chosen), "chosen_outcome": facts["values"].get(chosen),
               "best_outcome": facts["best"], "best_cells": [move + 1 for move, value in facts["values"].items()
                                                                      if value == facts["best"]]}
    if isinstance(player, ProgramPlayer):
        scores = player.scores(board)
        details["legal_move_scores"] = {move_text(move): scores[move] for move in facts["moves"]}
        if player.program["kind"] == "move_scoring_program":
            details["legal_move_features"] = {
                move_text(move): move_features(board, move, player.program["features"])
                for move in facts["moves"]}
    return details


def trace_against_perfect(player, learner_starts):
    environment = TrainingEnvironment(PerfectPlayer())
    board = environment.reset(learner_starts=learner_starts)
    decisions, first_error = [], None
    done = False
    while not done:
        details = decision_details(player, board)
        move = details["chosen_cell"] - 1
        if details["best_outcome"] >= 0 and details["chosen_outcome"] == -1 and first_error is None:
            first_error = len(decisions)
        if move not in legal_moves(board):
            decisions.append(details)
            return {"learner_starts": learner_starts, "reward": -1,
                    "first_nonlosing_to_losing_decision": first_error,
                    "illegal_forfeit": True, "decisions": decisions}
        board, reward, done = environment.step(move)
        details["board_after_opponent_reply"] = board_text(board)
        decisions.append(details)
    return {"learner_starts": learner_starts, "reward": reward,
            "first_nonlosing_to_losing_decision": first_error,
            "illegal_forfeit": False, "decisions": decisions}


def verify_programs(arguments):
    root, plan = load_plan(arguments.run)
    for seed in plan["teacher_seeds"]:
        extracted = require_stage(root, seed, "extract")
        folder = stage_folder(root, seed, "verify")
        settings = {"extraction_sha256": file_hash(extracted / "stage_complete.json"),
                    "all_candidates": True, "domain": "all reachable nonterminal boards"}
        if not begin_stage(folder, settings):
            continue
        teacher, programs = selected_players(root, seed, plan["device"])
        players = {"perfect_reference": PerfectPlayer(), "neural_teacher": teacher,
                   "neural_without_masking": teacher.raw_action, **programs}
        for method in ("board_cells", "board_tactics"):
            players[method + "_without_masking"] = programs[method].raw_action
        checks = {name: check_player(player) for name, player in players.items()}
        if checks["perfect_reference"]["optimal_outcome"]["violations"]:
            raise ValueError("Reference minimax failed its own exhaustive outcome check.")
        traces = {name: [trace_against_perfect(player, starts) for starts in (True, False)]
                  for name, player in {"neural_teacher": teacher, **programs}.items()}
        write_json(folder / "selected_policy_checks.json", checks)
        write_json(folder / "game_traces.json", traces)
        candidate_rows = []
        for method in METHODS:
            extraction = read_json(extracted / method / "extraction_details.json")
            for candidate in extraction["candidates"]:
                if candidate["candidate"] == extraction["selected"]["candidate"]:
                    result = checks[method]
                else:
                    player = ProgramPlayer.load(extracted / method / "candidates" / f"{candidate['candidate']}.json")
                    result = check_player(player)
                candidate_rows.append({
                    "Method": METHODS[method], "Candidate": candidate["candidate"],
                    "Nodes": candidate["nodes"], "Validation agreement": f"{candidate['validation']['agreement']:.2%}",
                    **{label + ": violations": result[name]["violations"] for name, label in PROPERTY_NAMES.items()},
                })
        write_table(folder / "all_candidate_checks.csv", candidate_rows)
        lines = [f"# Exhaustive behavior checks: teacher seed {seed}", "",
                 f"Checked all {len(reachable_boards()):,} reachable decision boards. Counts below mean violations / eligible boards.",
                 "These diagnostics include test states; they are not fresh held-out evaluation.", "",
                 "| Player | Illegal moves | Missed immediate wins | Avoidable immediate losses | Worse eventual outcomes |",
                 "|---|---:|---:|---:|---:|"]
        for name, result in checks.items():
            counts = [f"{result[prop]['violations']}/{result[prop]['eligible_boards']}" for prop in PROPERTY_NAMES]
            lines.append("| " + METHODS.get(name, name.replace("_", " ")) + " | " + " | ".join(counts) + " |")
        lines += ["", "Legality of filtered programs is enforced by construction. Minimax may skip an immediate "
                  "win for another forced win, or allow immediate defeat when every move eventually loses. "
                  "The four properties therefore measure different preferences. This is exhaustive finite-state "
                  "checking of implemented rules, not a symbolic proof.", "", "## Counterexamples", ""]
        for name, result in checks.items():
            examples = result["optimal_outcome"]["counterexamples"]
            if examples:
                example = examples[0]
                lines += [f"### {METHODS.get(name, name.replace('_', ' '))}", "", "```text",
                          example["board"].replace(" / ", "\n"), "```", "",
                          f"Chooses {example['chosen_move']}. Best outcome: {example['best_outcome']}; chosen outcome: {example['chosen_outcome']}.", ""]
        (folder / "behavior_summary.md").write_text("\n".join(lines))
        trace_lines = ["# Games against perfect play", "", "X denotes the learner, O the rival. Cells use numbers 1-9.", ""]
        for name, games in traces.items():
            for game in games:
                seat = "first" if game["learner_starts"] else "second"
                trace_lines += [f"## {METHODS.get(name, name)} plays {seat}: reward {game['reward']:+g}", ""]
                for index, decision in enumerate(game["decisions"]):
                    trace_lines += [f"Decision {index + 1}", "", "```text", decision["board"].replace(" / ", "\n"), "```", "",
                                    f"Choose {decision['chosen_move']}; outcome {decision['chosen_outcome']}, best {decision['best_outcome']}.", ""]
                    if index == game["first_nonlosing_to_losing_decision"]:
                        trace_lines += ["**This move changes a nonlosing position into a forced loss.**", ""]
                    if "legal_move_scores" in decision:
                        trace_lines += ["| Legal move | Score |", "|---|---:|"]
                        trace_lines += [f"| {move} | {score:.6f} |" for move, score in decision["legal_move_scores"].items()]
                        trace_lines.append("")
        (folder / "games_against_perfect_play.md").write_text("\n".join(trace_lines))
        finish_stage(folder)
        print(f"Teacher {seed}: checked selected players and every extraction candidate.", flush=True)
