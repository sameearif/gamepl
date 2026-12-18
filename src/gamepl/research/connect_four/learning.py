"""Shared Double DQN update used by the sanity check and bounded teacher profile."""

import torch
from torch import nn
from functools import lru_cache


@lru_cache(maxsize=100000)
def tactical_preferences(board):
    from gamepl.games.connect_four import drop_disc, finished, legal_moves, winning_moves
    moves = legal_moves(board)
    positive = winning_moves(board)
    if not positive:
        positive = {move for move in moves if finished(drop_disc(board, move)) or
                    not winning_moves(drop_disc(board, move), -1)}
    negative = set(moves) - set(positive)
    return tuple(move in positive for move in range(7)), tuple(move in negative for move in range(7))


def tactical_ranking_loss(values, boards, margin=0.1):
    masks = [tactical_preferences(tuple(int(mark) for mark in board)) for board in boards]
    positive = torch.tensor([mask[0] for mask in masks], dtype=torch.bool, device=values.device)
    negative = torch.tensor([mask[1] for mask in masks], dtype=torch.bool, device=values.device)
    eligible = positive.any(1) & negative.any(1)
    if not bool(eligible.any().item()):
        return values.sum() * 0
    best_positive = values.masked_fill(~positive, -torch.inf).max(1).values
    best_negative = values.masked_fill(~negative, -torch.inf).max(1).values
    return torch.relu(margin + best_negative[eligible] - best_positive[eligible]).mean()


@torch.no_grad()
def double_dqn_targets(online, target, following, rewards, terminals, discount=0.99):
    """Online network chooses the legal action; target network evaluates it.

    Terminal rows never bootstrap, including full boards with no legal columns.
    With zero nonterminal rewards and bounded networks, these game targets are
    also in [-1, 1]. This helper does not silently clip unbounded network values.
    """
    allowed = following[:, :7] == 0
    if bool(((~terminals) & (~allowed.any(dim=1))).any().item()):
        raise ValueError("A nonterminal replay state has no legal column.")
    choices = online(following).masked_fill(~allowed, -torch.inf).argmax(dim=1)
    future = target(following).gather(1, choices[:, None]).squeeze(1)
    return rewards + discount * future.masked_fill(terminals, 0)


def optimize_batch(online, target, optimizer, batch, device, discount=0.99, tactical_weight=0.0):
    states, moves, rewards, following, terminals = zip(*batch)
    original_boards = states
    states = torch.tensor(states, dtype=torch.float32, device=device)
    following = torch.tensor(following, dtype=torch.float32, device=device)
    moves = torch.tensor(moves, dtype=torch.long, device=device)
    rewards = torch.tensor(rewards, dtype=torch.float32, device=device)
    terminals = torch.tensor(terminals, dtype=torch.bool, device=device)
    expected = double_dqn_targets(online, target, following, rewards, terminals, discount)
    values = online(states)
    predicted = values.gather(1, moves[:, None]).squeeze(1)
    loss = nn.functional.smooth_l1_loss(predicted, expected)
    if tactical_weight:
        loss = loss + tactical_weight * tactical_ranking_loss(values, original_boards)
    if not bool(torch.isfinite(loss).item()):
        raise ValueError("The learning loss is non-finite.")
    optimizer.zero_grad()
    loss.backward()
    nn.utils.clip_grad_norm_(online.parameters(), 10)
    optimizer.step()
    return float(loss.detach().cpu().item())
