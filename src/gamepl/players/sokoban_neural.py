"""Solver-supervised shared move scorer. Inference needs no reference solver."""

import numpy as np
import torch
from torch import nn

from gamepl.research.sokoban.features import FEATURE_NAMES, move_features


class SokobanNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = nn.Sequential(nn.Linear(len(FEATURE_NAMES), 64), nn.ReLU(),
                                    nn.Linear(64, 64), nn.ReLU(), nn.Linear(64, 1))

    def forward(self, features):
        return self.layers(features).squeeze(-1)


class NeuralPlayer:
    def __init__(self, network):
        self.network = network.eval()

    def __call__(self, level, state):
        features, legal = move_features(level, state)
        if not legal.any():
            raise ValueError("No legal actions.")
        with torch.no_grad():
            scores = self.network(torch.from_numpy(features)).numpy()
        return int(np.where(legal, scores, -np.inf).argmax())

    @classmethod
    def load(cls, path):
        checkpoint = torch.load(path, map_location="cpu", weights_only=True)
        if checkpoint["architecture"] != "sokoban_shared_24_64_64_v1":
            raise ValueError("Unknown Sokoban network architecture.")
        network = SokobanNetwork()
        network.load_state_dict(checkpoint["state_dict"])
        return cls(network)
