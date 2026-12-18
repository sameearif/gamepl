import torch

from gamepl.players.connect_four_neural import NeuralPlayer, SharedMoveNetwork
from gamepl.research.connect_four.learning import tactical_ranking_loss
from gamepl.research.connect_four.prepare import tactical_cases


def test_shared_network_shape_bounds_and_checkpoint(tmp_path):
    boards = [case["board"] for case in tactical_cases()[:4]]
    network = SharedMoveNetwork(16)
    scores = network(torch.tensor(boards, dtype=torch.float32))
    assert scores.shape == (4, 7)
    assert bool(((scores >= -1) & (scores <= 1)).all())
    path = tmp_path / "shared.pt"
    torch.save({"network_weights": network.state_dict(), "hidden_units": 16,
                "architecture": "shared_tactical", "network_version": 2, "bounded_values": True}, path)
    loaded = NeuralPlayer.load(path, "cpu")
    assert torch.allclose(loaded.network(torch.tensor(boards, dtype=torch.float32)), scores)


def test_tactical_ranking_loss_pushes_a_winning_score_above_wrong_moves():
    board = tactical_cases()[0]["board"]
    scores = torch.zeros(1, 7, requires_grad=True)
    loss = tactical_ranking_loss(scores, [board])
    loss.backward()
    assert float(loss.detach()) > 0
    assert float(scores.grad[0, 3]) < 0  # Gradient descent raises the immediate win in column 4.
    correct = torch.zeros(1, 7)
    correct[0, 3] = 1
    assert float(tactical_ranking_loss(correct, [board])) == 0
