import pytest
import torch
from torch import nn

from gamepl.players.connect_four_neural import ConnectFourNetwork, NeuralPlayer
from gamepl.research.connect_four.learning import double_dqn_targets


class FixedScores(nn.Module):
    def __init__(self, values):
        super().__init__()
        self.register_buffer("values", torch.tensor(values, dtype=torch.float32))

    def forward(self, states):
        return self.values.expand(len(states), -1)


def test_double_dqn_uses_online_selection_and_target_evaluation():
    online = FixedScores([.1, .9, .8, 0, 0, 0, 0])
    target = FixedScores([.1, .2, .7, 0, 0, 0, 0])
    following = torch.zeros(2, 42)
    following[1] = 1  # Terminal full board; no bootstrap even when every column is masked.
    rewards = torch.tensor([0., 1.])
    terminals = torch.tensor([False, True])
    result = double_dqn_targets(online, target, following, rewards, terminals)
    assert result.tolist() == pytest.approx([.99 * .2, 1.])
    following[0, 1] = 1  # Online's highest-scoring column is full.
    result = double_dqn_targets(online, target, following, rewards, terminals)
    assert result.tolist() == pytest.approx([.99 * .7, 1.])
    terminals[1] = False
    with pytest.raises(ValueError, match="no legal column"):
        double_dqn_targets(online, target, following, rewards, terminals)


def test_value_bounds_and_old_checkpoint_semantics(tmp_path):
    network = ConnectFourNetwork(16)
    with torch.no_grad():
        for parameter in network.parameters():
            parameter.zero_()
        network.layers[-1].bias.fill_(2.)
    path = tmp_path / "old.pt"
    torch.save({"network_weights": network.state_dict(), "hidden_units": 16}, path)
    old = NeuralPlayer.load(path, "cpu")
    assert not old.network.bounded_values
    assert old.network(torch.zeros(42)).tolist() == pytest.approx([2.] * 7)
    path = tmp_path / "new.pt"
    torch.save({"network_weights": network.state_dict(), "hidden_units": 16,
                "network_version": 2, "bounded_values": True}, path)
    new = NeuralPlayer.load(path, "cpu")
    assert new.network.bounded_values
    assert new.network(torch.zeros(42)).tolist() == pytest.approx([float(torch.tanh(torch.tensor(2.)))] * 7)
    values = ConnectFourNetwork(bounded_values=True)(torch.randn(32, 42) * 1000)
    assert torch.isfinite(values).all() and (values >= -1).all() and (values <= 1).all()


def test_new_checkpoints_cannot_omit_output_semantics(tmp_path):
    network = ConnectFourNetwork(16)
    path = tmp_path / "ambiguous.pt"
    torch.save({"network_weights": network.state_dict(), "hidden_units": 16, "network_version": 2}, path)
    with pytest.raises(ValueError, match="semantics"):
        NeuralPlayer.load(path, "cpu")
