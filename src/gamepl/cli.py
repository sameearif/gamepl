"""One named command for each step of the research workflow."""

import argparse


def positive_integer(value):
    result = int(value)
    if result < 1:
        raise argparse.ArgumentTypeError("Enter a positive whole number.")
    return result


def main():
    parser = argparse.ArgumentParser(prog="python -m gamepl", description="Readable programs from neural game players.")
    commands = parser.add_subparsers(dest="command", required=True)
    from gamepl.research.connect_four.commands import register
    register(commands, positive_integer)
    from gamepl.research.sokoban.pipeline import register as register_sokoban
    register_sokoban(commands)
    from gamepl.research.pong.pipeline import register as register_pong
    register_pong(commands)
    from gamepl.research.chess.pipeline import register as register_chess
    register_chess(commands)
    from gamepl.research.space_invaders.pipeline import register as register_invaders
    register_invaders(commands)
    commands.add_parser("play", help="Open the two-player Tic-tac-toe window.")
    training = commands.add_parser("train", help="Train neural teachers from game rewards.")
    training.add_argument("--run", default="first_run", help="A descriptive name for this complete experiment.")
    training.add_argument("--seeds", nargs="+", type=int, default=[42, 7, 123])
    training.add_argument("--episodes", type=positive_integer, default=50000)
    training.add_argument("--games", type=positive_integer, default=1000, help="Games per opponent in the later evaluation step.")
    training.add_argument("--device", choices=["auto", "cpu", "mps"], default="auto")
    descriptions = {
        "collect": "Collect the teachers' decisions on every reachable decision board.",
        "extract": "Learn and select six kinds of readable policy programs.",
        "evaluate": "Compare selected players in games and measure descriptive test agreement.",
        "verify": "Check all candidates exhaustively and explain counterexamples.",
        "report": "Build readable research tables, figures, and the final report.",
    }
    for name, description in descriptions.items():
        command = commands.add_parser(name, help=description)
        command.add_argument("--run", default="first_run")
    arguments = parser.parse_args()
    try:
        if arguments.command in ("space-invaders", "spaceinvaders"):
            from gamepl.research.space_invaders.pipeline import dispatch
            dispatch(arguments)
        elif arguments.command == "chess":
            from gamepl.research.chess.pipeline import dispatch
            dispatch(arguments)
        elif arguments.command == "pong":
            from gamepl.research.pong.pipeline import dispatch
            dispatch(arguments)
        elif arguments.command == "sokoban":
            from gamepl.research.sokoban.pipeline import dispatch
            dispatch(arguments)
        elif arguments.command == "connect-four":
            from gamepl.research.connect_four.commands import dispatch
            dispatch(arguments)
        elif arguments.command == "play":
            from gamepl.ui.tic_tac_toe_window import play
            play()
        elif arguments.command == "train":
            from gamepl.research.training import train_teachers
            train_teachers(arguments)
        elif arguments.command == "collect":
            from gamepl.research.dataset import collect_examples
            collect_examples(arguments)
        elif arguments.command == "extract":
            from gamepl.research.extraction import extract_programs
            extract_programs(arguments)
        elif arguments.command == "evaluate":
            from gamepl.research.evaluation import evaluate_players
            evaluate_players(arguments)
        elif arguments.command == "verify":
            from gamepl.research.verification import verify_programs
            verify_programs(arguments)
        elif arguments.command == "report":
            from gamepl.research.report import build_report
            build_report(arguments)
    except FileNotFoundError as error:
        missing = str(error.filename or "")
        prerequisites = {
            "00_learning_sanity": ("learning sanity check", "sanity"),
            "01_neural_training": ("neural training", "train"),
            "01b_teacher_quality": ("teacher quality check", "quality"),
            "02_teacher_examples": ("teacher example collection", "collect"),
            "03_readable_policies": ("policy extraction", "extract"),
            "04_game_evaluation": ("game evaluation", "evaluate"),
            "05_tactical_checks": ("tactical checks", "verify"),
        }
        if arguments.command == "connect-four" and missing.endswith("stage_complete.json"):
            for directory, (description, command) in prerequisites.items():
                if directory in missing:
                    parser.exit(2, f"Cannot continue: this run has no completed {description}. "
                                "Complete earlier prerequisites first; stop if any quality check fails.\n"
                                f"Next stage: python -m gamepl connect-four {command} --run {arguments.run}\n")
        parser.exit(2, f"Cannot continue: required file not found: {missing}. Complete the preceding workflow step first.\n")
    except ValueError as error:
        parser.exit(2, f"Cannot continue: {error}\n")
    except ModuleNotFoundError as error:
        parser.exit(2, f"Missing dependency: {error.name}. Install requirements.txt in your project environment.\n")
    except KeyboardInterrupt:
        parser.exit(130, "\nStopped. Completed stages are preserved; interrupted stages are not treated as complete.\n")
