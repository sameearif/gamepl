"""DQN teachers trained from rewards against random and tactical opponents."""

import csv
import random
from collections import deque

import torch
from torch import nn

from gamepl.games.connect_four import legal_moves
from gamepl.players.connect_four_neural import make_network
from gamepl.players.connect_four_players import (
    Environment, RandomPlayer, TacticalPlayer, VariedSearchPlayer, VariedTacticalPlayer,
)
from gamepl.players.neural_player import choose_device
from gamepl.research.training import ReplayMemory
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, read_json, require, run_folder, software_versions, source_hash, stage, write_json,
)


def train(arguments):
    if arguments.search_depth > 4 or arguments.verification_plies > 6:
        raise ValueError("Use search depth 1-4 and verification prefix 1-6 plies; full-game solving is outside this pilot.")
    if arguments.episodes < 100:
        raise ValueError("Use at least 100 episodes; 50,000 is the initial study budget.")
    device = choose_device(arguments.device)
    root = run_folder(arguments.run)
    varied = arguments.profile in ("varied", "bounded_double", "shared_tactical")
    bounded = arguments.profile in ("bounded_double", "shared_tactical")
    architecture = "shared_tactical" if arguments.profile == "shared_tactical" else "board_mlp"
    tactical_weight = 1.0 if architecture == "shared_tactical" else 0.0
    if varied and arguments.search_depth <= 2:
        raise ValueError("For the varied profile, use --search-depth 3 or 4 to evaluate beyond the training horizon.")
    benchmark = None
    if varied:
        benchmark = read_json(root / "benchmark_plan.json")
        pool = require(root / "position_pool")
        if read_json(pool / "stage_settings.json") != benchmark:
            raise ValueError("Prepared benchmark settings changed.")
        if arguments.collection_games != benchmark["collection_games"]:
            raise ValueError("--collection-games must match the prepared benchmark.")
    if bounded:
        sanity_folder = require(root / "00_learning_sanity")
        sanity_result = read_json(sanity_folder / "sanity_result.json")
        if not sanity_result["passed"] or sanity_result["device"] != str(device):
            raise ValueError("A passing learning sanity check on this device is required before full training.")
        if sanity_result.get("architecture", "board_mlp") != architecture:
            raise ValueError("Sanity architecture must match the full teacher architecture.")
    plan = {"teacher_seeds": list(dict.fromkeys(arguments.seeds)), "episodes": arguments.episodes,
            "device": str(device), "games": arguments.games, "search_depth": arguments.search_depth,
            "collection_games": arguments.collection_games, "verification_plies": arguments.verification_plies,
            "collection_seed": 31415, "split_seed": 2718, "evaluation_seed": 2026,
            "fresh_check_seed": 2027, "hidden_units": 128, "batch_size": 128,
            "discount": 0.99, "learning_rate": 0.001, "replay_capacity": 50000,
            "target_sync_updates": 250, "updates_per_episode": 2,
            "opponents": "50% random, 50% immediate-win/block tactical",
            "methods": ["board_cells", "move_tactics", "squared_error_ensemble", "ranking_ensemble"],
            "board_depths": [4, 8, 12], "move_depths": [2, 3, 4, 6],
            "ensemble_depths": [1, 2, 3], "ensemble_stages": [5, 10, 20],
            "boosting_rate": 0.5, "source_sha256": source_hash(), "software": software_versions()}
    plan["training_profile"] = arguments.profile
    plan["algorithm"] = "Double DQN" if bounded else "DQN"
    plan["bounded_values"] = bounded
    plan["architecture"] = architecture
    plan["tactical_ranking_weight"] = tactical_weight
    plan["hidden_units"] = 64 if architecture == "shared_tactical" else 128
    if bounded:
        plan["sanity_sha256"] = file_hash(sanity_folder / "stage_complete.json")
    if varied:
        plan.update({"prepared_benchmark": True, "benchmark_plan_sha256": file_hash(root / "benchmark_plan.json"),
                     "baseline_run": benchmark["baseline_run"],
                     "collection_seed": benchmark["collection_seed"], "split_seed": benchmark["split_seed"],
                     "evaluation_seed": 95959, "fresh_check_seed": 96969,
                     "quality_thresholds": benchmark["quality_thresholds"],
                     "training_search_depth": 2,
                     "opponents": "30% random, 40% randomized safe tactical, 30% randomized depth-2 search",
                     "tactical_restart_probability": 0.4,
                     "restart_mix": "60% empty board, 20% immediate-win positions, 20% blockable-threat positions"})
    root.mkdir(parents=True, exist_ok=True)
    settings = root / "run_settings.json"
    if settings.exists() and read_json(settings) != plan:
        raise ValueError("This run has different settings. Choose a new --run name.")
    write_json(settings, plan)
    for seed in plan["teacher_seeds"]:
        folder = stage(root, seed, "train")
        if not begin(folder, {"plan": plan, "seed": seed}):
            continue
        random.seed(seed)
        generator = random.Random(seed)
        torch.manual_seed(seed)
        torch.set_num_threads(1)
        network = make_network(architecture, bounded_values=bounded).to(device)
        target = make_network(architecture, bounded_values=bounded).to(device)
        target.load_state_dict(network.state_dict())
        target.eval()
        optimizer = torch.optim.Adam(network.parameters(), lr=plan["learning_rate"])
        memory = ReplayMemory()
        recent = deque(maxlen=1000)
        random_rival, tactical_rival = RandomPlayer(seed + 1), TacticalPlayer()
        curriculum_wins, curriculum_blocks = [], []
        varied_tactical = VariedTacticalPlayer(seed + 2)
        varied_search = VariedSearchPlayer(seed + 3, depth=2, exploration=0.05)
        if varied:
            from gamepl.research.connect_four.curriculum import make_curriculum
            curriculum_wins, curriculum_blocks = make_curriculum(root, seed)
        mix_counts = {"empty_starts": 0, "win_starts": 0, "block_starts": 0,
                      "random_opponents": 0, "tactical_opponents": 0, "search_opponents": 0}
        environment = Environment(random_rival)
        updates = 0
        interval = max(1, min(5000, arguments.episodes // 10))
        print(f"Connect Four teacher {seed}: {arguments.episodes:,} episodes on {device}.", flush=True)
        with (folder / "training_progress.csv").open("w", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["Episodes", "Random move probability", "Recent mean reward"])
            for episode in range(1, arguments.episodes + 1):
                if varied:
                    opponent = generator.random()
                    environment.rival = random_rival if opponent < 0.3 else varied_tactical if opponent < 0.7 else varied_search
                    mix_counts["random_opponents" if opponent < 0.3 else "tactical_opponents" if opponent < 0.7 else "search_opponents"] += 1
                    restart = generator.random()
                    if restart < 0.2:
                        board = environment.reset(board=generator.choice(curriculum_wins))
                        mix_counts["win_starts"] += 1
                    elif restart < 0.4:
                        board = environment.reset(board=generator.choice(curriculum_blocks))
                        mix_counts["block_starts"] += 1
                    else:
                        board = environment.reset(learner_starts=bool(episode % 2))
                        mix_counts["empty_starts"] += 1
                else:
                    tactical_opponent = generator.random() < 0.5
                    environment.rival = tactical_rival if tactical_opponent else random_rival
                    mix_counts["tactical_opponents" if tactical_opponent else "random_opponents"] += 1
                    board = environment.reset(learner_starts=bool(episode % 2))
                    mix_counts["empty_starts"] += 1
                epsilon = max(0.05, 1 - 0.95 * episode / (arguments.episodes * 0.8))
                done = False
                while not done:
                    if generator.random() < epsilon:
                        move = generator.choice(legal_moves(board))
                    else:
                        with torch.no_grad():
                            state = torch.tensor(board, dtype=torch.float32, device=device)
                            move = int(network(state).masked_fill(state[:7] != 0, -torch.inf).argmax().item())
                    following, reward, done = environment.step(move)
                    memory.append((board, move, reward, following, done))
                    board = following
                recent.append(reward)
                if len(memory.transitions) >= 128:
                    for _ in range(2):
                        if bounded:
                            from gamepl.research.connect_four.learning import optimize_batch
                            batch = generator.sample(memory.transitions, 128)
                            optimize_batch(network, target, optimizer, batch, device, plan["discount"], tactical_weight=tactical_weight)
                            updates += 1
                            if updates % 250 == 0:
                                target.load_state_dict(network.state_dict())
                            continue
                        states, moves, rewards, following, terminals = zip(*generator.sample(memory.transitions, 128))
                        states = torch.tensor(states, dtype=torch.float32, device=device)
                        following = torch.tensor(following, dtype=torch.float32, device=device)
                        moves = torch.tensor(moves, dtype=torch.long, device=device)
                        rewards = torch.tensor(rewards, dtype=torch.float32, device=device)
                        terminals = torch.tensor(terminals, dtype=torch.bool, device=device)
                        with torch.no_grad():
                            future = target(following).masked_fill(following[:, :7] != 0, -torch.inf).max(1).values
                            expected = rewards + 0.99 * future.masked_fill(terminals, 0)
                        predicted = network(states).gather(1, moves[:, None]).squeeze(1)
                        loss = nn.functional.smooth_l1_loss(predicted, expected)
                        optimizer.zero_grad()
                        loss.backward()
                        nn.utils.clip_grad_norm_(network.parameters(), 10)
                        optimizer.step()
                        updates += 1
                        if updates % 250 == 0:
                            target.load_state_dict(network.state_dict())
                if episode % interval == 0 or episode == arguments.episodes:
                    mean = sum(recent) / len(recent)
                    writer.writerow([episode, epsilon, mean])
                    stream.flush()
                    torch.save({"network_weights": {key: value.detach().cpu() for key, value in network.state_dict().items()},
                                "hidden_units": plan["hidden_units"], "architecture": architecture,
                                "teacher_seed": seed, "episodes": episode,
                                "network_version": 2 if bounded else 1, "bounded_values": bounded,
                                "algorithm": plan["algorithm"]},
                               folder / "trained_neural_policy.pt")
                    print(f"  {episode:,} episodes | exploratory moves {epsilon:.1%} | recent reward {mean:+.3f}", flush=True)
        (folder / "training_summary.md").write_text(
            f"# Connect Four teacher {seed}\n\n{arguments.episodes:,} reward-based {plan['algorithm']} episodes on {device}.\n\n"
            "The player receives 42 relative board cells and returns seven column scores. Full columns are masked. "
            f"Architecture: {architecture}; two hidden layers of {plan['hidden_units']} ReLU units. "
            f"Profile: {arguments.profile}. Opponents: {plan['opponents']}. "
            f"Tactical ranking loss weight: {tactical_weight}. "
            f"Bounded output values: {bounded}. "
            "Empty-board episode seats alternate. Varied-profile tactical restarts are already learner-relative decision positions. "
            "Rewards: +1 win, -1 loss, 0 otherwise. Training progress includes exploration. "
            "The checkpoint saves inference weights, not optimizer state for interrupted-training resume.\n")
        write_json(folder / "training_mix.json", {**mix_counts, "curriculum_win_boards": len(curriculum_wins),
                   "curriculum_block_boards": len(curriculum_blocks)})
        finish(folder)
