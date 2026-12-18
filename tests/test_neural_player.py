import torch
import pytest

from gamepl.players.neural_player import ActionValueNetwork, NeuralPlayer
from gamepl.research.training import ReplayMemory


def test_masking_and_checkpoint_round_trip(tmp_path):
    network = ActionValueNetwork(16)
    with torch.no_grad():
        for parameter in network.parameters():
            parameter.zero_()
        network.layers[-1].bias[0] = 100
        network.layers[-1].bias[4] = 10
    player = NeuralPlayer(network, torch.device("cpu"))
    board = (1, -1, 0, 0, 0, 0, 0, 0, 0)
    assert player.raw_action(board) == 0
    assert player(board) == 4
    path = tmp_path / "teacher.pt"
    torch.save({"network_weights": network.state_dict(), "hidden_units": 16}, path)
    assert NeuralPlayer.load(path, "cpu")(board) == 4
    with pytest.raises(ValueError):
        player((1, 1, 1, -1, -1, 0, 0, 0, 0))


def test_replay_memory_replaces_old_transitions():
    memory = ReplayMemory(capacity=3)
    for transition in range(5):
        memory.append(transition)
    assert set(memory.transitions) == {2, 3, 4}
