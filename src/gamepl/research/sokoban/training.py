"""Multi-optimal-action solver imitation; validation-only checkpoint selection."""

import json
import random

import numpy as np
import torch

from gamepl.players.sokoban_neural import NeuralPlayer, SokobanNetwork


def network_scores(network, x, batch=2048):
    with torch.no_grad():
        return np.concatenate([network(torch.from_numpy(x[i:i + batch])).numpy() for i in range(0, len(x), batch)])


def train(folder, data, plan, seed):
    torch.manual_seed(seed)
    np.random.seed(seed)
    random.seed(seed)
    torch.set_num_threads(2)
    network = SokobanNetwork()
    optimizer = torch.optim.Adam(network.parameters(), lr=plan["learning_rate"])
    selected = data["split"] == "train"
    validation = data["split"] == "validation"
    x = torch.from_numpy(data["features"][selected])
    mask = torch.from_numpy(data["legal"][selected])
    optimal = torch.from_numpy(data["optimal"][selected])
    rng = torch.Generator().manual_seed(seed)
    history, best, best_epoch = [], -1., None
    best_state = None
    for epoch in range(1, plan["epochs"] + 1):
        permutation = torch.randperm(len(x), generator=rng)
        loss_total = 0.
        network.train()
        for indices in permutation.split(plan["batch_size"]):
            logits = network(x[indices]).masked_fill(~mask[indices], -1e9)
            # Maximize probability of any optimal action; arbitrary oracle ties are not penalized.
            correct = logits.masked_fill(~optimal[indices], -1e9)
            loss = (torch.logsumexp(logits, dim=1) - torch.logsumexp(correct, dim=1)).mean()
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite teacher training loss.")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(network.parameters(), 5.)
            optimizer.step()
            loss_total += float(loss.detach()) * len(indices)
        network.eval()
        scores = network_scores(network, data["features"][validation])
        actions = np.where(data["legal"][validation], scores, -np.inf).argmax(axis=1)
        accuracy = float(data["optimal"][validation][np.arange(len(actions)), actions].mean())
        history.append({"epoch": epoch, "training_loss": loss_total / len(x), "validation_optimal_action_rate": accuracy})
        if accuracy > best:
            best, best_epoch = accuracy, epoch
            best_state = {name: value.detach().clone() for name, value in network.state_dict().items()}
        if epoch % 20 == 0 or epoch == 1:
            print(f"Teacher {seed}, epoch {epoch}/{plan['epochs']}: loss {loss_total / len(x):.4f}, validation optimal {accuracy:.1%}.", flush=True)
    assert best_state is not None
    checkpoint = {"architecture": "sokoban_shared_24_64_64_v1", "seed": seed,
                  "method": "exact_solver_supervised_multi_optimal_action_imitation", "state_dict": best_state,
                  "selected_epoch": best_epoch, "validation_optimal_action_rate": best}
    torch.save(checkpoint, folder / "policy.pt")
    network.load_state_dict(best_state)
    original = network_scores(network, data["features"][selected][:64])
    loaded = network_scores(NeuralPlayer.load(folder / "policy.pt").network, data["features"][selected][:64])
    assert np.array_equal(original, loaded), "Checkpoint round-trip changed inference."
    (folder / "training_history.json").write_text(json.dumps(history, indent=2) + "\n")
    summary = {k: v for k, v in checkpoint.items() if k != "state_dict"}
    summary["training_loss_first_epoch"] = history[0]["training_loss"]
    summary["training_loss_final_epoch"] = history[-1]["training_loss"]
    summary["checkpoint_roundtrip_exact"] = True
    (folder / "training_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary
