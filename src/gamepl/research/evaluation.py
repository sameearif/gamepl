"""Gameplay and descriptive test agreement for validation-selected policies."""

from gamepl.games.tic_tac_toe import legal_moves
from gamepl.players.program_player import ProgramPlayer
from gamepl.players.reference_players import PerfectPlayer, RandomPlayer
from gamepl.research.dataset import load_examples
from gamepl.research.environment import TrainingEnvironment
from gamepl.research.extraction import METHODS, imitation_metrics
from gamepl.research.output_files import (
    begin_stage, file_hash, finish_stage, load_plan, read_json, require_stage,
    stage_folder, write_json, write_table,
)


def play_matches(player, rival, games):
    environment = TrainingEnvironment(rival)
    counts = {"wins": 0, "draws": 0, "losses": 0, "illegal_move_forfeits": 0}
    for episode in range(games):
        board = environment.reset(learner_starts=episode % 2 == 0)
        while True:
            move = player(board)
            if type(move) is not int or move not in legal_moves(board):
                counts["losses"] += 1
                counts["illegal_move_forfeits"] += 1
                break
            board, reward, done = environment.step(move)
            if done:
                counts["wins" if reward > 0 else "losses" if reward < 0 else "draws"] += 1
                break
    return counts


def selected_players(root, seed, device):
    from gamepl.players.neural_player import NeuralPlayer

    trained = require_stage(root, seed, "train")
    extracted = require_stage(root, seed, "extract")
    teacher = NeuralPlayer.load(trained / "trained_neural_policy.pt", device)
    programs = {method: ProgramPlayer.load(extracted / method / "selected_program.json")
                for method in METHODS}
    return teacher, programs


def evaluate_players(arguments):
    root, plan = load_plan(arguments.run)
    for seed in plan["teacher_seeds"]:
        dataset = require_stage(root, seed, "collect")
        extracted = require_stage(root, seed, "extract")
        folder = stage_folder(root, seed, "evaluate")
        settings = {"extraction_sha256": file_hash(extracted / "stage_complete.json"),
                    "dataset_sha256": file_hash(dataset / "stage_complete.json"),
                    "games_per_opponent": plan["evaluation_games"], "random_seed": plan["evaluation_seed"]}
        if not begin_stage(folder, settings):
            continue
        splits = load_examples(dataset)
        teacher, programs = selected_players(root, seed, plan["device"])
        players = {"random_reference": RandomPlayer(plan["evaluation_seed"] + 1),
                   "perfect_reference": PerfectPlayer(), "neural_teacher": teacher, **programs}
        results, table, unfiltered_table = {}, [], []
        for name, player in players.items():
            result = {
                "against_random": play_matches(player, RandomPlayer(plan["evaluation_seed"]), plan["evaluation_games"]),
                "against_perfect": play_matches(player, PerfectPlayer(), plan["evaluation_games"]),
            }
            if name in programs:
                result["test_imitation"] = imitation_metrics(player, splits["test"])
                if player.program["kind"] == "board_decision_tree":
                    result["unfiltered_against_random"] = play_matches(
                        player.raw_action, RandomPlayer(plan["evaluation_seed"]), plan["evaluation_games"])
                    result["unfiltered_against_perfect"] = play_matches(
                        player.raw_action, PerfectPlayer(), plan["evaluation_games"])
                    for opponent in ("random", "perfect"):
                        counts = result[f"unfiltered_against_{opponent}"]
                        unfiltered_table.append({
                            "Player without legal filtering": METHODS[name],
                            "Opponent": opponent.title(), "Wins": counts["wins"],
                            "Draws": counts["draws"], "Losses": counts["losses"],
                            "Losses caused by illegal moves": counts["illegal_move_forfeits"],
                        })
            results[name] = result
            random_game, perfect_game = result["against_random"], result["against_perfect"]
            table.append({"Player": METHODS.get(name, name.replace("_", " ").title()),
                          "Random opponent: wins": random_game["wins"],
                          "Random opponent: draws": random_game["draws"],
                          "Random opponent: losses": random_game["losses"],
                          "Perfect opponent: wins": perfect_game["wins"],
                          "Perfect opponent: draws": perfect_game["draws"],
                          "Perfect opponent: losses": perfect_game["losses"],
                          "Descriptive test agreement": f"{result['test_imitation']['agreement']:.2%}" if name in programs else "Not applicable"})
            print(f"Teacher {seed} | {name}: random W/D/L {random_game['wins']}/{random_game['draws']}/{random_game['losses']}.", flush=True)
        write_json(folder / "evaluation_details.json", results)
        write_table(folder / "game_results.csv", table)
        write_table(folder / "unfiltered_game_results.csv", unfiltered_table)
        (folder / "evaluation_summary.md").write_text(
            f"# Game evaluation: teacher seed {seed}\n\nEach player plays {plan['evaluation_games']:,} games "
            "against each opponent, alternating first and second seats. Random opponents use the same "
            "initial seed for each comparison. Perfect play uses fixed lowest-cell tie breaking.\n\n"
            "See game_results.csv for the comparison. Extracted policies use legal-action filtering. "
            "For board classifiers, evaluation_details.json also records unfiltered game results; "
            "an illegal move forfeits the game and counts as a loss.\n\n"
            "Test agreement is descriptive: the original exploratory study exposed these board states. "
            "No test value is used to select the policies. Perfect-opponent draws do not prove perfect play.\n"
        )
        finish_stage(folder)
