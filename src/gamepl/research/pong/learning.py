"""Reference-supervised neural controllers and validation-selected tree programs."""

import json

import numpy as np
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
import torch

from gamepl.players.pong_players import NeuralPlayer, PongNetwork, nodes, program_scores, program_text

METHODS = ("kinematic_tree", "trajectory_tree", "squared_ensemble", "ranking_ensemble")


def scores(network, x):
    with torch.no_grad():
        return np.concatenate([network(torch.from_numpy(x[i:i + 2048])).numpy() for i in range(0, len(x), 2048)])


def train(folder, data, plan, seed):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    train, val = data["split"] == "train", data["split"] == "validation"
    x = torch.from_numpy(data["x"][train])
    y = torch.from_numpy(data["labels"][train]).long()
    network = PongNetwork()
    optimizer = torch.optim.Adam(network.parameters(), lr=plan["learning_rate"])
    rng = torch.Generator().manual_seed(seed)
    best, selected, best_state, history = -1., None, None, []
    for epoch in range(1, plan["epochs"] + 1):
        network.train()
        total = 0.
        for indices in torch.randperm(len(x), generator=rng).split(plan["batch_size"]):
            loss = torch.nn.functional.cross_entropy(network(x[indices]), y[indices])
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite Pong training loss.")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(network.parameters(), 5.)
            optimizer.step()
            total += float(loss.detach()) * len(indices)
        network.eval()
        fidelity = float((scores(network, data["x"][val]).argmax(axis=1) == data["labels"][val]).mean())
        history.append({"epoch": epoch, "training_loss": total / len(x), "validation_reference_agreement": fidelity})
        if fidelity > best:
            best, selected = fidelity, epoch
            best_state = {k: v.detach().clone() for k, v in network.state_dict().items()}
        if epoch == 1 or epoch % 20 == 0:
            print(f"Pong teacher {seed}: epoch {epoch}/{plan['epochs']}, validation agreement {fidelity:.2%}.", flush=True)
    network.load_state_dict(best_state)
    torch.save({"architecture": "pong_10_64_64_3_v1", "state_dict": best_state, "seed": seed,
                "method": "analytic_reference_supervised_action_imitation", "selected_epoch": selected}, folder / "policy.pt")
    assert np.array_equal(scores(network, data["x"][train][:64]), scores(NeuralPlayer.load(folder / "policy.pt").network, data["x"][train][:64]))
    if not history[-1]["training_loss"] < history[0]["training_loss"]:
        raise ValueError("Pong training failed to reduce loss.")
    (folder / "history.json").write_text(json.dumps(history, indent=2) + "\n")
    (folder / "summary.json").write_text(json.dumps({"seed": seed, "selected_epoch": selected,
             "validation_reference_agreement": best, "checkpoint_roundtrip_exact": True}, indent=2) + "\n")


def export(model, classifier=False):
    tree = model.tree_
    def visit(i):
        if tree.children_left[i] == tree.children_right[i]:
            if classifier:
                values = [0.] * 3
                for c, value in zip(model.classes_, tree.value[i][0]):
                    values[int(c)] = float(value)
            else:
                values = tree.value[i, :, 0].tolist()
            return {"value": values}
        return {"feature": int(tree.feature[i]), "threshold": float(tree.threshold[i]),
                "left": visit(tree.children_left[i]), "right": visit(tree.children_right[i])}
    return visit(0)


def candidates(method, x, labels, plan):
    if method.endswith("tree"):
        input_type = "kinematic" if method == "kinematic_tree" else "trajectory"
        used = x[:, :6] if input_type == "kinematic" else x
        depths = plan["raw_depths"] if input_type == "kinematic" else plan["trajectory_depths"]
        for depth in depths:
            fitted = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(used, labels)
            yield f"depth_{depth}", {"language_version": 1, "game": "pong", "method": method,
                  "input": input_type, "rate": 1., "trees": [export(fitted, True)]}, fitted.predict(used)
        return
    targets = np.eye(3)[labels]
    for depth in plan["ensemble_depths"]:
        predictions, trees = np.zeros_like(targets), []
        for count in range(1, max(plan["ensemble_counts"]) + 1):
            if method == "ranking_ensemble":
                p = np.exp(predictions - predictions.max(axis=1, keepdims=True))
                residual = targets - p / p.sum(axis=1, keepdims=True)
            else:
                residual = targets - predictions
            fitted = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(x, residual)
            trees.append(export(fitted))
            predictions += plan["ensemble_rate"] * fitted.predict(x)
            if count in plan["ensemble_counts"]:
                yield f"depth_{depth}_trees_{count}", {"language_version": 1, "game": "pong", "method": method,
                      "input": "trajectory", "rate": plan["ensemble_rate"], "trees": list(trees)}, predictions.argmax(axis=1)


def extract(folder, teacher_path, data, plan):
    player = NeuralPlayer.load(teacher_path)
    train, val = data["split"] == "train", data["split"] == "validation"
    train_labels = scores(player.network, data["x"][train]).argmax(axis=1)
    val_labels = scores(player.network, data["x"][val]).argmax(axis=1)
    np.save(folder / "train_teacher_labels.npy", train_labels)
    np.save(folder / "validation_teacher_labels.npy", val_labels)
    selections = {}
    for method in METHODS:
        path = folder / method
        path.mkdir()
        records, programs = [], {}
        for name, program, fitted_actions in candidates(method, data["x"][train], train_labels, plan):
            predicted = program_scores(program, data["x"][train]).argmax(axis=1)
            if not np.array_equal(predicted, fitted_actions):
                raise ValueError("Export changed fitted actions.")
            actions = program_scores(program, data["x"][val]).argmax(axis=1)
            record = {"candidate": name, "nodes": sum(nodes(t) for t in program["trees"]),
                      "validation_teacher_agreement": float((actions == val_labels).mean())}
            records.append(record)
            programs[name] = program
            (path / f"{name}.json").write_text(json.dumps(program, indent=2) + "\n")
        selected = min(records, key=lambda r: (-r["validation_teacher_agreement"], r["nodes"], r["candidate"]))
        chosen = programs[selected["candidate"]]
        (path / "selected_program.json").write_text(json.dumps(chosen, indent=2) + "\n")
        (path / "selected_program.txt").write_text(program_text(chosen))
        (path / "candidates.json").write_text(json.dumps(records, indent=2) + "\n")
        selections[method] = selected
        print(f"Pong {method}: {selected['nodes']} nodes, {selected['validation_teacher_agreement']:.2%} validation teacher agreement.", flush=True)
    (folder / "selections.json").write_text(json.dumps(selections, indent=2) + "\n")
