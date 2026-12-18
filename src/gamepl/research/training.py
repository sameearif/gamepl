"""Reward-based DQN training against a mixture of reference opponents."""

import csv
import random
from collections import deque

import torch
from torch import nn

from gamepl.games.tic_tac_toe import legal_moves
from gamepl.players.neural_player import ActionValueNetwork, choose_device
from gamepl.players.reference_players import PerfectPlayer, RandomPlayer
from gamepl.research.environment import TrainingEnvironment
from gamepl.research.output_files import (
    begin_stage, finish_stage, read_json, run_folder, software_versions,
    stage_folder, write_json,
)


class ReplayMemory:
    """Uniform sampling from a bounded ring of experience tuples."""

    def __init__(self, capacity=50000):
        self.capacity = capacity
        self.transitions = []
        self.next_slot = 0

    def append(self, transition):
        if len(self.transitions) < self.capacity:
            self.transitions.append(transition)
        else:
            self.transitions[self.next_slot] = transition
        self.next_slot = (self.next_slot + 1) % self.capacity


def train_teachers(arguments):
    if arguments.episodes < 100:
        raise ValueError("Use at least 100 training episodes (50,000 for the study).")
    seeds = list(dict.fromkeys(arguments.seeds))
    device = choose_device(arguments.device)
    plan = {
        "teacher_seeds": seeds, "training_episodes": arguments.episodes,
        "device": str(device), "split_seed": 42, "extraction_seed": 42,
        "evaluation_seed": 2026, "evaluation_games": arguments.games,
        "algorithm": "DQN", "hidden_units": 128, "discount": 0.99,
        "learning_rate": 0.001, "replay_capacity": 50000, "batch_size": 128,
        "updates_per_episode": 2, "target_sync_updates": 250,
        "perfect_opponent_probability": 0.5,
        "exploration": "1.0 to 0.05 over first 80% of episodes",
        "software": software_versions(),
    }
    root = run_folder(arguments.run)
    root.mkdir(parents=True, exist_ok=True)
    plan_file = root / "run_settings.json"
    if plan_file.exists() and read_json(plan_file) != plan:
        raise ValueError("This run already has different settings or software. Choose a new --run name.")
    write_json(plan_file, plan)
    for seed in seeds:
        folder = stage_folder(root, seed, "train")
        if not begin_stage(folder, {"plan": plan, "teacher_seed": seed}):
            continue
        train_one_teacher(seed, device, plan, folder)
        finish_stage(folder)


def train_one_teacher(seed, device, plan, folder):
    random.seed(seed)
    generator = random.Random(seed)
    torch.manual_seed(seed)
    torch.set_num_threads(1)
    network = ActionValueNetwork(plan["hidden_units"]).to(device)
    target_network = ActionValueNetwork(plan["hidden_units"]).to(device)
    target_network.load_state_dict(network.state_dict())
    target_network.eval()
    optimizer = torch.optim.Adam(network.parameters(), lr=plan["learning_rate"])
    memory = ReplayMemory(plan["replay_capacity"])
    random_rival, perfect_rival = RandomPlayer(seed + 1), PerfectPlayer()
    environment = TrainingEnvironment(random_rival)
    recent_rewards = deque(maxlen=1000)
    update_count = 0
    log_interval = max(1, min(5000, plan["training_episodes"] // 10))
    print(f"Teacher seed {seed}: {plan['training_episodes']:,} episodes on {device}.", flush=True)
    with (folder / "training_progress.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Episodes completed", "Random move probability", "Recent average training reward"])
        for episode in range(1, plan["training_episodes"] + 1):
            environment.rival = perfect_rival if generator.random() < 0.5 else random_rival
            board = environment.reset(learner_starts=bool(episode % 2))
            exploration = max(0.05, 1 - 0.95 * episode / (plan["training_episodes"] * 0.8))
            done = False
            while not done:
                if generator.random() < exploration:
                    move = generator.choice(legal_moves(board))
                else:
                    with torch.no_grad():
                        state = torch.tensor(board, dtype=torch.float32, device=device)
                        move = int(network(state).masked_fill(state != 0, -torch.inf).argmax().item())
                next_board, reward, done = environment.step(move)
                memory.append((board, move, reward, next_board, done))
                board = next_board
            recent_rewards.append(reward)
            if len(memory.transitions) >= plan["batch_size"]:
                for _ in range(plan["updates_per_episode"]):
                    batch = generator.sample(memory.transitions, plan["batch_size"])
                    states, moves, rewards, following, terminals = zip(*batch)
                    states = torch.tensor(states, dtype=torch.float32, device=device)
                    following = torch.tensor(following, dtype=torch.float32, device=device)
                    moves = torch.tensor(moves, dtype=torch.long, device=device)
                    rewards = torch.tensor(rewards, dtype=torch.float32, device=device)
                    terminals = torch.tensor(terminals, dtype=torch.bool, device=device)
                    with torch.no_grad():
                        future = target_network(following).masked_fill(following != 0, -torch.inf).max(1).values
                        future = future.masked_fill(terminals, 0)
                        expected = rewards + plan["discount"] * future
                    predicted = network(states).gather(1, moves[:, None]).squeeze(1)
                    loss = nn.functional.smooth_l1_loss(predicted, expected)
                    optimizer.zero_grad()
                    loss.backward()
                    nn.utils.clip_grad_norm_(network.parameters(), 10)
                    optimizer.step()
                    update_count += 1
                    if update_count % plan["target_sync_updates"] == 0:
                        target_network.load_state_dict(network.state_dict())
            if episode % log_interval == 0 or episode == plan["training_episodes"]:
                average_reward = sum(recent_rewards) / len(recent_rewards)
                writer.writerow([episode, f"{exploration:.4f}", f"{average_reward:.4f}"])
                stream.flush()
                torch.save({
                    "network_weights": {name: value.detach().cpu() for name, value in network.state_dict().items()},
                    "hidden_units": plan["hidden_units"], "teacher_seed": seed,
                    "episodes_completed": episode,
                }, folder / "trained_neural_policy.pt")
                print(f"  {episode:>6,} episodes | random moves {exploration:.1%} | recent reward {average_reward:+.3f}", flush=True)
    (folder / "training_summary.md").write_text(
        f"# Neural teacher: seed {seed}\n\nTrained for {plan['training_episodes']:,} episodes on {device}.\n\n"
        "The network receives nine board values and predicts nine move values. Occupied cells "
        "are masked out. Each step includes the opponent response. Rewards are +1 win, -1 loss, "
        "0 otherwise. Opponents are an equal-probability mixture of random and perfect play.\n\n"
        "Training rewards include exploratory moves; they are not evaluation win rates. "
        "The saved policy contains inference weights, not optimizer state for resuming an interrupted training run.\n"
    )
