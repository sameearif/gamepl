"""Exact local tactical checks on sampled states and a bounded opening prefix."""

from functools import lru_cache
import csv

from gamepl.games.connect_four import (
    EMPTY_BOARD, board_text, drop_disc, finished, legal_moves, rival_view, winning_moves,
)
from gamepl.players.connect_four_players import Environment, SearchPlayer
from gamepl.players.connect_four_program import ProgramPlayer
from gamepl.research.connect_four.dataset import load_examples, sample_positions
from gamepl.research.connect_four.evaluation import players_for
from gamepl.research.connect_four.extraction import METHODS
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, load_plan, require, stage, write_json, write_table,
)


def opening_prefix(plies):
    boards = set()

    def visit(board, depth):
        if finished(board) or board in boards:
            return
        boards.add(board)
        if depth < plies:
            for column in legal_moves(board):
                visit(rival_view(drop_disc(board, column)), depth + 1)
    visit(EMPTY_BOARD, 0)
    return boards


@lru_cache(maxsize=100000)
def facts(board):
    moves = legal_moves(board)
    safe = frozenset(column for column in moves if finished(drop_disc(board, column)) or
                     not winning_moves(drop_disc(board, column), -1))
    return moves, winning_moves(board), safe


def check_player(player, boards):
    result = {name: {"eligible": 0, "violations": 0, "examples": []}
              for name in ("legality", "take_immediate_win", "avoid_immediate_loss")}
    for board in boards:
        moves, wins, safe = facts(board)
        chosen = player(board)
        valid = type(chosen) is int and chosen in moves
        tests = {"legality": (True, not valid),
                 "take_immediate_win": (bool(wins), not valid or chosen not in wins),
                 "avoid_immediate_loss": (bool(safe) and len(safe) < len(moves), not valid or chosen not in safe)}
        for name, (eligible, violation) in tests.items():
            if eligible:
                result[name]["eligible"] += 1
                if violation:
                    result[name]["violations"] += 1
                    if len(result[name]["examples"]) < 3:
                        result[name]["examples"].append({"board": board_text(board), "chosen_column": chosen + 1,
                                                         "winning_columns": [column + 1 for column in sorted(wins)],
                                                         "safe_columns": [column + 1 for column in sorted(safe)]})
    return result


def trace(player, depth, first):
    environment = Environment(SearchPlayer(depth))
    board = environment.reset(learner_starts=first)
    decisions, done = [], False
    while not done:
        moves, wins, safe = facts(board)
        column = player(board)
        decisions.append({"board": board_text(board), "column": column + 1,
                          "missed_immediate_win": bool(wins) and column not in wins,
                          "allowed_avoidable_immediate_loss": bool(safe) and column not in safe})
        board, reward, done = environment.step(column)
    return {"learner_starts": first, "reward": reward, "decisions": decisions}


def verify(arguments):
    root, plan = load_plan(arguments.run)
    pool = require(root / "position_pool")
    constructed = []
    if plan.get("prepared_benchmark"):
        from gamepl.games.connect_four import parse_board
        with (pool / "constructed_tactical_cases.csv").open(newline="") as stream:
            constructed = [parse_board(row["Board"]) for row in csv.DictReader(stream)]
    prefix = opening_prefix(plan["verification_plies"])
    independent = sample_positions(max(50, plan["collection_games"] // 5), plan["fresh_check_seed"])
    for seed in plan["teacher_seeds"]:
        dataset = require(stage(root, seed, "collect"))
        extracted = require(stage(root, seed, "extract"))
        folder = stage(root, seed, "verify")
        if not begin(folder, {"extraction": file_hash(extracted / "stage_complete.json"),
                              "prefix_plies": plan["verification_plies"], "fresh_seed": plan["fresh_check_seed"]}):
            continue
        examples = load_examples(dataset)
        sampled = {row["board"] for rows in examples.values() for row in rows}
        fresh = set(independent) - sampled
        domains = {"Opening prefix (bounded exhaustive)": sorted(prefix),
                   "Teacher-example positions (sampled)": sorted(sampled),
                   "Additional positions (sampled, novel exact boards)": sorted(fresh)}
        if constructed:
            domains["Constructed tactical cases (coverage, not statistical sample)"] = constructed
        teacher, programs = players_for(root, seed, plan)
        players = {"neural_teacher": teacher, **programs,
                   "neural_without_masking": teacher.raw_action,
                   "board_tree_without_masking": programs["board_cells"].raw_action}
        details, rows = {}, []
        for name, player in players.items():
            details[name] = {}
            for domain, boards in domains.items():
                checks = check_player(player, boards)
                details[name][domain] = checks
                for property_name, result in checks.items():
                    rows.append({"Player": METHODS.get(name, name.replace("_", " ")),
                                 "Checked domain": domain, "Boards": len(boards), "Property": property_name.replace("_", " "),
                                 "Eligible boards": result["eligible"], "Violations": result["violations"]})
        write_json(folder / "tactical_check_details.json", details)
        write_json(folder / "domain_sizes.json", {name: len(boards) for name, boards in domains.items()})
        write_table(folder / "tactical_checks.csv", rows)
        lines = ["# Connect Four tactical diagnostics", "",
                 "This is NOT exhaustive verification of Connect Four. Each tactical predicate is exact on a checked board; coverage is bounded or sampled.", ""]
        lines += [f"- {name}: {len(boards):,} boards" for name, boards in domains.items()]
        lines += ["", "Additional boards exclude exact teacher-example boards but may share mirror groups or trajectories. "
                  "Do not treat them as an independent statistical test. There is no exact eventual-outcome property here: "
                  "the search opponent is depth limited. Filtered legality is enforced by the legal-column selector.", "",
                  "| Player | Domain | Property | Violations / eligible |", "|---|---|---|---:|"]
        for row in rows:
            lines.append(f"| {row['Player']} | {row['Checked domain']} | {row['Property']} | {row['Violations']}/{row['Eligible boards']} |")
        for name, domains_checked in details.items():
            for property_name in ("take_immediate_win", "avoid_immediate_loss"):
                examples_found = domains_checked["Teacher-example positions (sampled)"][property_name]["examples"]
                if examples_found:
                    example = examples_found[0]
                    lines += ["", f"## {name}: {property_name.replace('_', ' ')}", "", "```text",
                              example["board"].replace(" / ", "\n"), "```", "",
                              f"Chosen column: {example['chosen_column']}; winning columns: {example['winning_columns']}; safe columns: {example['safe_columns']}."]
        (folder / "behavior_summary.md").write_text("\n".join(lines) + "\n")
        trace_lines, traces = ["# Games against bounded search", "", f"Search horizon: {plan['search_depth']} plies. X is the learner.", ""], {}
        for name, player in {"neural_teacher": teacher, **programs}.items():
            traces[name] = [trace(player, plan["search_depth"], first) for first in (True, False)]
            for game in traces[name]:
                trace_lines += [f"## {name}, {'first' if game['learner_starts'] else 'second'} seat, reward {game['reward']:+g}", ""]
                for decision in game["decisions"]:
                    trace_lines += ["```text", decision["board"].replace(" / ", "\n"), "```",
                                    f"Choose column {decision['column']}. Missed immediate win: {decision['missed_immediate_win']}. "
                                    f"Allowed avoidable immediate loss: {decision['allowed_avoidable_immediate_loss']}.", ""]
        (folder / "games_against_search.md").write_text("\n".join(trace_lines))
        write_json(folder / "game_traces.json", traces)
        finish(folder)
        print(f"Teacher {seed}: checked three declared domains; results are bounded/sample-based.", flush=True)
