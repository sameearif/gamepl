"""Human-named commands for the Connect Four experiment."""


def register(parent, positive_integer):
    game = parent.add_parser("connect-four", help="Play Connect Four or run its research pipeline.")
    commands = game.add_subparsers(dest="connect_four_action", required=True)
    commands.add_parser("play", help="Open the animated two-player Connect Four game.")
    diagnosis = commands.add_parser("diagnose", help="Inspect archived teacher scores without training or changing weights.")
    diagnosis.add_argument("--run", default="robust_run")
    diagnosis.add_argument("--device", choices=["auto", "cpu", "mps"], default="cpu")
    diagnosis.add_argument("--label", default="teacher_score_review")
    sanity = commands.add_parser("sanity", help="Check bounded Double DQN on a tiny training-only tactical set.")
    sanity.add_argument("--run", default="bounded_run")
    sanity.add_argument("--device", choices=["auto", "cpu", "mps"], default="auto")
    sanity.add_argument("--steps", type=positive_integer, default=2000)
    sanity.add_argument("--seed", type=int, default=42)
    sanity.add_argument("--rollouts", type=positive_integer, default=4, help="Complete-game continuations per candidate root move.")
    sanity.add_argument("--architecture", choices=["board_mlp", "shared_tactical"], default="board_mlp")
    prepare = commands.add_parser("prepare", help="Freeze a new benchmark excluding the previous run's mirror groups.")
    prepare.add_argument("--run", default="robust_run")
    prepare.add_argument("--baseline", default="first_run")
    prepare.add_argument("--exclude-runs", nargs="*", default=[], help="Additional prior benchmarks whose mirror groups must be excluded.")
    prepare.add_argument("--reuse-pool", help="Copy an unchanged frozen benchmark into a new run without resampling.")
    prepare.add_argument("--collection-games", type=positive_integer, default=1000)
    prepare.add_argument("--benchmark-seed", type=int, default=8675309)
    prepare.add_argument("--split-seed", type=int, default=161803)
    train = commands.add_parser("train", help="Train three neural teachers from rewards.")
    train.add_argument("--run", default="first_run")
    train.add_argument("--seeds", nargs="+", type=int, default=[42, 7, 123])
    train.add_argument("--episodes", type=positive_integer, default=50000)
    train.add_argument("--device", choices=["auto", "cpu", "mps"], default="auto")
    train.add_argument("--profile", choices=["baseline", "varied", "bounded_double", "shared_tactical"], default="baseline")
    train.add_argument("--games", type=positive_integer, default=200, help="Evaluation games per opponent.")
    train.add_argument("--search-depth", type=positive_integer, default=2, help="Bounded evaluation opponent horizon (1-4 plies).")
    train.add_argument("--collection-games", type=positive_integer, default=1000)
    train.add_argument("--verification-plies", type=positive_integer, default=4, help="Exhaustively check opening positions through this many moves (1-6).")
    for name, description in {
        "collect": "Sample legal games and collect neural teacher decisions.",
        "extract": "Extract four kinds of readable policy programs.",
        "evaluate": "Evaluate selected policies against three reference opponents.",
        "verify": "Check tactical properties on sampled states and a bounded prefix.",
        "report": "Write readable tables, figures, and the transfer report.",
        "quality": "Assess teacher suitability before collecting labels or extracting programs.",
    }.items():
        command = commands.add_parser(name, help=description)
        command.add_argument("--run", default="first_run")


def dispatch(arguments):
    from importlib import import_module

    action = arguments.connect_four_action
    if action == "play":
        from gamepl.ui.connect_four_window import play
        play()
    else:
        modules = {"train": "training", "collect": "dataset", "extract": "extraction",
                   "evaluate": "evaluation", "verify": "verification", "report": "report",
                   "prepare": "prepare", "quality": "quality", "diagnose": "diagnosis", "sanity": "sanity"}
        module = import_module(f"gamepl.research.connect_four.{modules[action]}")
        getattr(module, action)(arguments)
