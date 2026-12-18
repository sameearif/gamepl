"""42-cell, seven-action neural Connect Four teacher."""

import torch
from torch import nn
from functools import lru_cache

from gamepl.games.connect_four import legal_moves
from gamepl.players.neural_player import choose_device


class ConnectFourNetwork(nn.Module):
    def __init__(self, hidden_units=128, bounded_values=False):
        super().__init__()
        self.bounded_values = bounded_values
        self.layers = nn.Sequential(nn.Linear(42, hidden_units), nn.ReLU(),
                                    nn.Linear(hidden_units, hidden_units), nn.ReLU(),
                                    nn.Linear(hidden_units, 7))

    def forward(self, board):
        values = self.layers(board)
        return torch.tanh(values) if self.bounded_values else values


@lru_cache(maxsize=100000)
def encoded_moves(board):
    from gamepl.research.connect_four.features import move_features
    scales = (1, 1, 7, 7, 1, 3, 5, 69, 69)
    moves = legal_moves(board)
    return tuple(tuple(value / scale for value, scale in zip(move_features(board, column), scales))
                 if column in moves else (0.,) * 9 for column in range(7))


class SharedMoveNetwork(nn.Module):
    """Learn one score function shared across legal moves; features are disclosed domain knowledge."""

    def __init__(self, hidden_units=64, bounded_values=True):
        super().__init__()
        self.bounded_values = bounded_values
        self.layers = nn.Sequential(nn.Linear(9, hidden_units), nn.ReLU(),
                                    nn.Linear(hidden_units, hidden_units), nn.ReLU(), nn.Linear(hidden_units, 1))

    def forward(self, boards):
        single = boards.ndim == 1
        batch = boards[None, :] if single else boards
        features = [encoded_moves(tuple(int(mark) for mark in board)) for board in batch.detach().cpu().tolist()]
        values = self.layers(torch.tensor(features, dtype=torch.float32, device=boards.device)).squeeze(-1)
        if self.bounded_values:
            values = torch.tanh(values)
        return values[0] if single else values


def make_network(architecture="board_mlp", hidden_units=None, bounded_values=False):
    if architecture == "board_mlp":
        return ConnectFourNetwork(hidden_units or 128, bounded_values)
    if architecture == "shared_tactical":
        return SharedMoveNetwork(hidden_units or 64, bounded_values)
    raise ValueError(f"Unknown neural architecture: {architecture}")


class NeuralPlayer:
    def __init__(self, network, device):
        self.network, self.device = network.eval(), device

    @torch.no_grad()
    def raw_action(self, board):
        state = torch.tensor(board, dtype=torch.float32, device=self.device)
        return int(self.network(state).argmax().item())

    @torch.no_grad()
    def __call__(self, board):
        if not legal_moves(board):
            raise ValueError("No legal columns remain.")
        state = torch.tensor(board, dtype=torch.float32, device=self.device)
        return int(self.network(state).masked_fill(state[:7] != 0, -torch.inf).argmax().item())

    @classmethod
    def load(cls, path, device="auto"):
        device = choose_device(device)
        saved = torch.load(path, weights_only=True, map_location="cpu")
        if saved.get("network_version", 1) >= 2 and "bounded_values" not in saved:
            raise ValueError("A version-2 checkpoint must declare its value-output semantics.")
        network = make_network(saved.get("architecture", "board_mlp"), saved["hidden_units"],
                               bounded_values=saved.get("bounded_values", False))
        network.load_state_dict(saved["network_weights"])
        return cls(network.to(device), device)
