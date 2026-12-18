"""A tiny training-set fit check before another full teacher experiment."""

import random

import torch

from gamepl.games.connect_four import board_text, legal_moves
from gamepl.players.connect_four_neural import make_network, NeuralPlayer
from gamepl.players.connect_four_players import Environment, TacticalPlayer
from gamepl.players.neural_player import choose_device
from gamepl.research.connect_four.curriculum import make_curriculum
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, read_json, require, run_folder, write_json, write_table,
)
from gamepl.research.connect_four.learning import optimize_batch
from gamepl.research.connect_four.verification import facts


def complete_training_trajectories(boards, generator, rollouts):
    """Exercise every root action, then record real learner/opponent transitions to termination."""
    environment = Environment(TacticalPlayer())
    tactical = TacticalPlayer()
    root_transitions, continuations = [], []
    for board in boards:
        for move in legal_moves(board):
            environment.reset(board=board)
            following, reward, done = environment.step(move)
            root_transitions.append((board, move, reward, following, done))
            if done:
                continue
            for _ in range(rollouts):
                state = environment.reset(board=following)
                terminal = False
                while not terminal:
                    action = generator.choice(legal_moves(state)) if generator.random() < .5 else tactical(state)
                    next_state, outcome, terminal = environment.step(action)
                    continuations.append((state, action, outcome, next_state, terminal))
                    state = next_state
    return root_transitions, continuations


def balanced_training_batch(roots, continuations, generator, size=128):
    """Keep root decisions represented while also learning their future states."""
    if not continuations:
        return generator.choices(roots, k=size)
    first = size // 2
    return generator.choices(roots, k=first) + generator.choices(continuations, k=size - first)


def sanity(arguments):
    root = run_folder(arguments.run)
    pool = require(root / "position_pool")
    device = choose_device(arguments.device)
    folder = root / "00_learning_sanity"
    settings = {"pool_sha256": file_hash(pool / "stage_complete.json"), "seed": arguments.seed,
                "steps": arguments.steps, "device": str(device), "boards_per_kind": 12,
                "continuation_rollouts": arguments.rollouts, "dataset": "complete trajectories, half-root batches",
                "architecture": arguments.architecture, "tactical_weight": 1.0 if arguments.architecture == "shared_tactical" else 0.0,
                "target": "Double DQN", "bounded_values": True,
                "criteria": "All tiny-set wins/blocks correct; terminal prediction mean absolute error <= 0.10"}
    if not begin(folder, settings):
        result = read_json(folder / "sanity_result.json")
        print(f"Learning sanity: {'PASS' if result['passed'] else 'NEEDS ATTENTION'}")
        if not result["passed"]:
            raise ValueError("The saved sanity check failed. Review learning_sanity.md before any full training.")
        return
    torch.manual_seed(arguments.seed)
    torch.set_num_threads(1)
    generator = random.Random(arguments.seed)
    wins, blocks = make_curriculum(root, arguments.seed)
    if min(len(wins), len(blocks)) < 12:
        raise ValueError("Need at least twelve independent training boards of each tactical kind.")
    win_boards, block_boards = generator.sample(wins, 12), generator.sample(blocks, 12)
    boards = win_boards + block_boards
    roots, continuations = complete_training_trajectories(boards, generator, arguments.rollouts)
    transitions = roots + continuations
    online = make_network(arguments.architecture, bounded_values=True).to(device)
    target = make_network(arguments.architecture, bounded_values=True).to(device)
    target.load_state_dict(online.state_dict())
    target.eval()
    optimizer = torch.optim.Adam(online.parameters(), lr=0.001)
    progress = []
    interval = max(1, arguments.steps // 10)
    for update in range(1, arguments.steps + 1):
        batch = balanced_training_batch(roots, continuations, generator)
        loss = optimize_batch(online, target, optimizer, batch, device, tactical_weight=settings["tactical_weight"])
        if update % 250 == 0:
            target.load_state_dict(online.state_dict())
        if update % interval == 0 or update == arguments.steps:
            progress.append({"Gradient updates": update, "Training loss": loss})
            print(f"Sanity update {update:,}/{arguments.steps:,}: loss {loss:.6f}", flush=True)
    player = NeuralPlayer(online, device)
    win_errors = block_errors = 0
    decisions = []
    for index, board in enumerate(boards):
        chosen = player(board)
        moves, immediate, safe = facts(board)
        error = chosen not in immediate if index < 12 else chosen not in safe
        with torch.no_grad():
            scores = online(torch.tensor(board, dtype=torch.float32, device=device)).detach().cpu().tolist()
        unsafe = [move for move in moves if move not in safe]
        win_errors += index < 12 and error
        block_errors += index >= 12 and error
        decisions.append({"Training case": "Immediate win" if index < 12 else "Blockable threat",
                          "Board": board_text(board), "Chosen column": chosen + 1,
                          "Winning columns": " ".join(str(move + 1) for move in sorted(immediate)),
                          "Safe columns": " ".join(str(move + 1) for move in sorted(safe)),
                          "Correct tactical choice": not error,
                          "Best safe score minus best unsafe score":
                          max(scores[move] for move in safe) - max(scores[move] for move in unsafe) if safe and unsafe else None,
                          **{f"Column {move + 1} score": scores[move] for move in range(7)}})
    terminal_errors = []
    with torch.no_grad():
        for board, move, reward, _, terminal in transitions:
            if terminal:
                scores = online(torch.tensor(board, dtype=torch.float32, device=device))
                terminal_errors.append(abs(float(scores[move].item()) - reward))
    mean_error = sum(terminal_errors) / len(terminal_errors) if terminal_errors else None
    passed = win_errors == 0 and block_errors == 0 and mean_error is not None and mean_error <= 0.10
    result = {"passed": passed, "device": str(device), "bounded_values": True, "algorithm": "Double DQN",
              "architecture": arguments.architecture, "tactical_weight": settings["tactical_weight"],
              "winning_board_errors": win_errors, "blocking_board_errors": block_errors,
              "terminal_mean_absolute_error": mean_error, "terminal_transitions": len(terminal_errors),
              "training_boards": len(boards), "transitions": len(transitions), "steps": arguments.steps,
              "root_transitions": len(roots), "continuation_transitions": len(continuations),
              "continuation_rollouts": arguments.rollouts,
              "scope": "Memorization/plumbing check on a tiny training set, not a generalization or teacher-quality result."}
    write_json(folder / "sanity_result.json", result)
    write_table(folder / "training_progress.csv", progress)
    write_table(folder / "training_case_decisions.csv", decisions)
    torch.save({"network_weights": {name: value.detach().cpu() for name, value in online.state_dict().items()},
                "hidden_units": 64 if arguments.architecture == "shared_tactical" else 128,
                "architecture": arguments.architecture, "network_version": 2, "bounded_values": True,
                "algorithm": "Double DQN", "sanity_only": True}, folder / "sanity_network.pt")
    (folder / "learning_sanity.md").write_text(
        f"# Learning sanity: {'PASS' if passed else 'NEEDS ATTENTION'}\n\n"
        f"Immediate-win errors: {win_errors}/12. Blocking errors: {block_errors}/12.\n\n"
        f"Terminal prediction mean absolute error: {mean_error}. Updates: {arguments.steps}. Device: {device}.\n\n"
        f"Architecture: {arguments.architecture}. Tactical ranking loss weight: {settings['tactical_weight']}.\n\n"
        "The 24 boards are training-only curriculum states. Explicit benchmark and constructed-case mirror groups "
        "are excluded. Every root move is recorded, and nonterminal results are followed to game termination "
        "with a mixture of random/tactical learner moves against the tactical opponent. "
        "Batches are half root transitions and half continuations so root decisions are not drowned out. "
        "The same bounded network and Double DQN update used for full training are exercised. "
        "A pass shows the learner can fit this tiny set, not that a trained teacher generalizes. "
        "The sanity network is never used to initialize full teachers.\n\n"
        "If this check fails, stop before the 50,000-episode runs and inspect training_case_decisions.csv.\n")
    finish(folder)
    print(f"Learning sanity: {'PASS' if passed else 'NEEDS ATTENTION'}; report: {folder / 'learning_sanity.md'}")
    if not passed:
        raise ValueError("Tiny tactical fit check failed. Stop before full training; keep the saved diagnosis.")
