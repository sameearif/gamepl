"""Fresh seeded games and final test agreement; bounded search is not perfect."""

from gamepl.games.connect_four import legal_moves
from gamepl.players.connect_four_neural import NeuralPlayer
from gamepl.players.connect_four_players import (
    Environment, RandomPlayer, SearchPlayer, TacticalPlayer, VariedSearchPlayer, VariedTacticalPlayer,
)
from gamepl.players.connect_four_program import ProgramPlayer
from gamepl.research.connect_four.dataset import load_examples
from gamepl.research.connect_four.extraction import METHODS, agreement
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, load_plan, require, stage, write_json, write_table,
)


def matches(player, rival, games):
    environment = Environment(rival)
    counts = {"wins": 0, "draws": 0, "losses": 0, "illegal_forfeits": 0,
              "first_seat_losses": 0, "second_seat_losses": 0}
    for game in range(games):
        board = environment.reset(learner_starts=game % 2 == 0)
        while True:
            move = player(board)
            if type(move) is not int or move not in legal_moves(board):
                reward, done = -1, True
                counts["illegal_forfeits"] += 1
            else:
                board, reward, done = environment.step(move)
            if done:
                counts["wins" if reward > 0 else "losses" if reward < 0 else "draws"] += 1
                if reward < 0:
                    counts["first_seat_losses" if game % 2 == 0 else "second_seat_losses"] += 1
                break
    return counts


def players_for(root, seed, plan):
    trained = require(stage(root, seed, "train"))
    extracted = require(stage(root, seed, "extract"))
    teacher = NeuralPlayer.load(trained / "trained_neural_policy.pt", plan["device"])
    programs = {method: ProgramPlayer.load(extracted / method / "selected_program.json") for method in METHODS}
    return teacher, programs


def evaluate(arguments):
    root, plan = load_plan(arguments.run)
    for seed in plan["teacher_seeds"]:
        dataset = require(stage(root, seed, "collect"))
        extracted = require(stage(root, seed, "extract"))
        folder = stage(root, seed, "evaluate")
        if not begin(folder, {"extraction": file_hash(extracted / "stage_complete.json"),
                              "games": plan["games"], "seed": plan["evaluation_seed"], "search_depth": plan["search_depth"]}):
            continue
        teacher, programs = players_for(root, seed, plan)
        players = {"neural_teacher": teacher, **programs}
        rows, details = [], {}
        test = load_examples(dataset)["test"]
        for name, player in players.items():
            result = {}
            opponents = [("random", RandomPlayer(plan["evaluation_seed"])),
                         ("tactical", TacticalPlayer()),
                         ("bounded_search", SearchPlayer(plan["search_depth"]))]
            if plan.get("prepared_benchmark"):
                opponents += [("randomized_tactical", VariedTacticalPlayer(plan["evaluation_seed"] + 500)),
                              ("randomized_search", VariedSearchPlayer(plan["evaluation_seed"] + 501,
                                                                       depth=plan["search_depth"], exploration=0))]
            for rival_name, rival in opponents:
                game = matches(player, rival, plan["games"])
                result[rival_name] = game
                rows.append({"Player": METHODS.get(name, "Neural teacher"), "Opponent": rival_name,
                             "Wins": game["wins"], "Draws": game["draws"], "Losses": game["losses"],
                             "Losses when playing first": game["first_seat_losses"],
                             "Losses when playing second": game["second_seat_losses"],
                             "Illegal forfeits": game["illegal_forfeits"]})
            if name in programs:
                result["test_agreement"] = agreement(player, test)
            details[name] = result
            print(f"Teacher {seed}: evaluated {name} against {len(opponents)} opponents.", flush=True)
        raw = programs["board_cells"].raw_action
        details["unfiltered_board_tree"] = {"random": matches(raw, RandomPlayer(plan["evaluation_seed"]), plan["games"]),
                                           "bounded_search": matches(raw, SearchPlayer(plan["search_depth"]), plan["games"])}
        for opponent, result in details["unfiltered_board_tree"].items():
            rows.append({"Player": "Board-cell tree WITHOUT masking", "Opponent": opponent,
                         "Wins": result["wins"], "Draws": result["draws"], "Losses": result["losses"],
                         "Losses when playing first": result["first_seat_losses"],
                         "Losses when playing second": result["second_seat_losses"],
                         "Illegal forfeits": result["illegal_forfeits"]})
        write_table(folder / "game_results.csv", rows)
        write_json(folder / "evaluation_details.json", details)
        (folder / "evaluation_summary.md").write_text(
            f"# Connect Four evaluation\n\n{plan['games']} games per opponent, alternating seats. "
            f"Search depth: {plan['search_depth']} plies. This is a bounded heuristic opponent, NOT a perfect solver. "
            "Deterministic opponents repeat trajectories and game counts are not independent evidence of perfect play. "
            "The final test split is evaluated only after validation selection; do not tune using it. "
            "Any later tuning makes that test result exploratory. See game_results.csv for seat-specific losses.\n")
        finish(folder)
