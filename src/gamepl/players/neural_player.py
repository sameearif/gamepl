"""A small action-value network with optional macOS MPS acceleration."""

import torch
from torch import nn

from gamepl.games.tic_tac_toe import legal_moves


def choose_device(requested="auto"):
    available = torch.backends.mps.is_available()
    if requested == "mps" and not available:
        raise ValueError("MPS is unavailable in this Python environment; use --device cpu.")
    return torch.device("mps" if requested == "mps" or requested == "auto" and available else "cpu")


class ActionValueNetwork(nn.Module):
    def __init__(self, hidden_units=128):
        super().__init__()
        self.layers = nn.Sequential(
            nn.Linear(9, hidden_units), nn.ReLU(),
            nn.Linear(hidden_units, hidden_units), nn.ReLU(), nn.Linear(hidden_units, 9),
        )

    def forward(self, boards):
        return self.layers(boards)


class NeuralPlayer:
    def __init__(self, network, device):
        self.network = network.eval()
        self.device = device

    @torch.no_grad()
    def raw_action(self, board):
        values = torch.tensor(board, dtype=torch.float32, device=self.device)
        return int(self.network(values).argmax().item())

    @torch.no_grad()
    def __call__(self, board):
        if not legal_moves(board):
            raise ValueError("No legal moves remain.")
        values = torch.tensor(board, dtype=torch.float32, device=self.device)
        scores = self.network(values).masked_fill(values != 0, -torch.inf)
        return int(scores.argmax().item())

    @classmethod
    def load(cls, path, device="auto"):
        chosen_device = choose_device(device)
        saved = torch.load(path, map_location="cpu", weights_only=True)
        network = ActionValueNetwork(saved["hidden_units"])
        network.load_state_dict(saved["network_weights"])
        return cls(network.to(chosen_device), chosen_device)
