"""Three supervised joint-action teachers and four fixed extraction families."""

import json

import numpy as np
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
import torch

from gamepl.players.space_invaders_players import NeuralPlayer, Network, nodes, program_scores, program_text

METHODS = ("kinematic_tree", "trajectory_tree", "squared_ensemble", "ranking_ensemble")


def scores(network, x):
    with torch.no_grad():
        return np.concatenate([network(torch.from_numpy(x[i:i + 2048])).numpy() for i in range(0, len(x), 2048)])


def train(folder, data, plan, seed):
    torch.manual_seed(seed)
    torch.set_num_threads(2)
    train, val = data["split"] == "train", data["split"] == "validation"
    x, labels = torch.from_numpy(data["x"][train]), torch.from_numpy(data["labels"][train]).long()
    net = Network()
    optimizer = torch.optim.Adam(net.parameters(), lr=plan["learning_rate"])
    generator = torch.Generator().manual_seed(seed)
    best, best_state, best_epoch, history = -1., None, None, []
    for epoch in range(1, plan["epochs"] + 1):
        total = 0.
        for indices in torch.randperm(len(x), generator=generator).split(plan["batch_size"]):
            loss = torch.nn.functional.cross_entropy(net(x[indices]), labels[indices])
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite shooter training loss.")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(), 5.)
            optimizer.step()
            total += float(loss.detach()) * len(indices)
        actions = scores(net, data["x"][val]).argmax(axis=1)
        accuracy = float((actions == data["labels"][val]).mean())
        history.append({"epoch": epoch, "training_loss": total / len(x), "validation_reference_agreement": accuracy})
        if accuracy > best:
            best, best_epoch = accuracy, epoch
            best_state = {k: v.detach().clone() for k, v in net.state_dict().items()}
        if epoch == 1 or epoch % 20 == 0:
            print(f"Shooter teacher {seed}: epoch {epoch}/{plan['epochs']}, validation agreement {accuracy:.2%}.", flush=True)
    if not history[-1]["training_loss"] < history[0]["training_loss"]:
        raise ValueError("Shooter learning failed to decrease loss.")
    torch.save({"architecture": "space_invaders_18_64_64_6_v1", "state_dict": best_state,
                "seed": seed, "selected_epoch": best_epoch, "method": "reference_supervised_joint_action_imitation"}, folder / "policy.pt")
    net.load_state_dict(best_state)
    assert np.array_equal(scores(net, data["x"][train][:64]), scores(NeuralPlayer.load(folder / "policy.pt").network, data["x"][train][:64]))
    (folder / "history.json").write_text(json.dumps(history, indent=2) + "\n")
    (folder / "summary.json").write_text(json.dumps({"seed": seed, "selected_epoch": best_epoch,
        "validation_reference_agreement": best, "checkpoint_roundtrip_exact": True}, indent=2) + "\n")


def export(model, classifier=False):
    t = model.tree_
    def visit(i):
        if t.children_left[i] == t.children_right[i]:
            if classifier:
                values = [0.] * 6
                for c, score in zip(model.classes_, t.value[i][0]):
                    values[int(c)] = float(score)
            else:
                values = t.value[i, :, 0].tolist()
            return {"value": values}
        return {"feature": int(t.feature[i]), "threshold": float(t.threshold[i]),
                "left": visit(t.children_left[i]), "right": visit(t.children_right[i])}
    return visit(0)


def candidates(method, x, labels, plan):
    if method.endswith("tree"):
        mode = "kinematic" if method == "kinematic_tree" else "trajectory"
        inputs = x[:, :8] if mode == "kinematic" else x
        depths = plan["raw_depths"] if mode == "kinematic" else plan["trajectory_depths"]
        for depth in depths:
            fitted = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(inputs, labels)
            yield f"depth_{depth}", {"language_version": 1, "game": "space_invaders", "method": method,
                  "input": mode, "rate": 1., "trees": [export(fitted, True)]}, fitted.predict(inputs)
        return
    target = np.eye(6)[labels]
    for depth in plan["ensemble_depths"]:
        output, trees = np.zeros_like(target), []
        for count in range(1, max(plan["ensemble_counts"]) + 1):
            if method == "ranking_ensemble":
                p = np.exp(output - output.max(axis=1, keepdims=True))
                residual = target - p / p.sum(axis=1, keepdims=True)
            else:
                residual = target - output
            fitted = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(x, residual)
            trees.append(export(fitted))
            output += plan["ensemble_rate"] * fitted.predict(x)
            if count in plan["ensemble_counts"]:
                yield f"depth_{depth}_trees_{count}", {"language_version": 1, "game": "space_invaders", "method": method,
                    "input": "trajectory", "rate": plan["ensemble_rate"], "trees": list(trees)}, output.argmax(axis=1)


def extract(folder, teacher_path, data, plan):
    model = NeuralPlayer.load(teacher_path)
    train, val = data["split"] == "train", data["split"] == "validation"
    labels = scores(model.network, data["x"][train]).argmax(axis=1)
    validation_labels = scores(model.network, data["x"][val]).argmax(axis=1)
    selections = {}
    for method in METHODS:
        path = folder / method
        path.mkdir()
        records, programs = [], {}
        for name, program, fitted_actions in candidates(method, data["x"][train], labels, plan):
            if not np.array_equal(program_scores(program, data["x"][train]).argmax(axis=1), fitted_actions):
                raise ValueError("Portable shooter program changed fitted actions.")
            action = program_scores(program, data["x"][val]).argmax(axis=1)
            record = {"candidate": name, "nodes": sum(nodes(t) for t in program["trees"]),
                      "validation_teacher_agreement": float((action == validation_labels).mean())}
            records.append(record)
            programs[name] = program
            (path / f"{name}.json").write_text(json.dumps(program, indent=2) + "\n")
        selected = min(records, key=lambda r: (-r["validation_teacher_agreement"], r["nodes"], r["candidate"]))
        chosen = programs[selected["candidate"]]
        (path / "selected_program.json").write_text(json.dumps(chosen, indent=2) + "\n")
        (path / "selected_program.txt").write_text(program_text(chosen))
        (path / "candidates.json").write_text(json.dumps(records, indent=2) + "\n")
        selections[method] = selected
        print(f"Shooter {method}: {selected['nodes']} nodes, {selected['validation_teacher_agreement']:.2%} validation teacher agreement.", flush=True)
    (folder / "selections.json").write_text(json.dumps(selections, indent=2) + "\n")
