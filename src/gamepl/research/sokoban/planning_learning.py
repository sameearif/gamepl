"""Full-board value supervision and portable heuristic distillation."""

import json

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
import torch

from gamepl.players.sokoban_planner import BoardValueNetwork, NeuralHeuristic, heuristic_text, program_values
from gamepl.players.sokoban_program import node_count
from gamepl.research.sokoban.extraction import export_tree

METHODS = ("board_value_tree", "geometry_value_tree", "squared_value_ensemble", "absolute_value_ensemble")


def predictions(network, x, batch=2048):
    with torch.no_grad():
        return np.concatenate([network(torch.from_numpy(x[i:i + batch])).numpy() for i in range(0, len(x), batch)])


def train(folder, data, plan, seed):
    torch.set_num_threads(2)
    torch.manual_seed(seed)
    network = BoardValueNetwork()
    optimizer = torch.optim.Adam(network.parameters(), lr=plan["learning_rate"])
    train = data["split"] == "train"
    val = data["split"] == "validation"
    x, y = torch.from_numpy(data["boards"][train]), torch.from_numpy(data["target"][train])
    rng, history, best = torch.Generator().manual_seed(seed), [], float("inf")
    best_state, best_epoch = None, None
    for epoch in range(1, plan["epochs"] + 1):
        total = 0.
        network.train()
        for indices in torch.randperm(len(x), generator=rng).split(plan["batch_size"]):
            loss = torch.nn.functional.smooth_l1_loss(network(x[indices]), y[indices])
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite full-board training loss.")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(network.parameters(), 5.)
            optimizer.step()
            total += float(loss.detach()) * len(indices)
        network.eval()
        mae = float(np.abs(predictions(network, data["boards"][val]) - data["target"][val]).mean())
        history.append({"epoch": epoch, "training_huber_loss": total / len(x), "validation_mae_steps": mae * 32})
        if mae < best:
            best, best_epoch = mae, epoch
            best_state = {k: v.detach().clone() for k, v in network.state_dict().items()}
        if epoch == 1 or epoch % 20 == 0:
            print(f"Board-value teacher {seed}: epoch {epoch}/{plan['epochs']}, validation MAE {mae * 32:.2f} steps.", flush=True)
    if not history[-1]["training_huber_loss"] < history[0]["training_huber_loss"]:
        raise ValueError("Board-value teacher did not improve its training loss.")
    torch.save({"architecture": "sokoban_board_value_144_128_128_v1", "state_dict": best_state,
                "seed": seed, "selected_epoch": best_epoch, "validation_mae_steps": best * 32,
                "method": "exact_distance_supervision_with_64_step_deadlock_target"}, folder / "policy.pt")
    network.load_state_dict(best_state)
    loaded = NeuralHeuristic.load(folder / "policy.pt")
    assert np.array_equal(predictions(network, data["boards"][train][:64]),
                          predictions(loaded.network, data["boards"][train][:64]))
    (folder / "history.json").write_text(json.dumps(history, indent=2) + "\n")
    (folder / "summary.json").write_text(json.dumps({"seed": seed, "selected_epoch": best_epoch,
          "validation_mae_steps": best * 32, "checkpoint_roundtrip_exact": True}, indent=2) + "\n")


def candidates(method, x, target, plan):
    if method.endswith("tree"):
        for depth in plan["tree_depths"]:
            model = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(x, target)
            yield f"depth_{depth}", model, [export_tree(model)], 1.
        return
    loss = "squared_error" if method == "squared_value_ensemble" else "absolute_error"
    for depth in plan["ensemble_depths"]:
        for count in plan["ensemble_counts"]:
            model = GradientBoostingRegressor(loss=loss, max_depth=depth, n_estimators=count,
                learning_rate=plan["ensemble_rate"], random_state=42).fit(x, target)
            rate = plan["ensemble_rate"]
            constant = float(np.asarray(model.init_.constant_).ravel()[0])
            trees = [{"value": constant / rate}] + [export_tree(t[0]) for t in model.estimators_]
            yield f"depth_{depth}_trees_{count}", model, trees, rate


def extract(folder, teacher_path, data, plan):
    teacher = NeuralHeuristic.load(teacher_path)
    training = np.flatnonzero(data["split"] == "train")
    rng = np.random.default_rng(plan["distillation_seed"])
    indices = rng.choice(training, min(plan["distillation_states"], len(training)), replace=False)
    validation = data["split"] == "validation"
    train_target = predictions(teacher.network, data["boards"][indices])
    val_target = predictions(teacher.network, data["boards"][validation])
    selections = {}
    for method in METHODS:
        path = folder / method
        path.mkdir()
        mode = "board" if method == "board_value_tree" else "geometry"
        key = "boards" if mode == "board" else "geometry"
        x, val_x = data[key][indices], data[key][validation]
        records, programs = [], {}
        for name, fitted, trees, rate in candidates(method, x, train_target, plan):
            program = {"language_version": 2, "game": "sokoban_value", "method": method,
                       "input": mode, "rate": rate, "trees": trees}
            if not np.allclose(program_values(program, x), fitted.predict(x), rtol=0, atol=1e-10):
                raise ValueError("Portable heuristic export changed predictions.")
            record = {"candidate": name, "nodes": sum(node_count(t) for t in trees),
                      "validation_teacher_mae_steps": float(np.abs(program_values(program, val_x) - val_target).mean() * 32)}
            records.append(record)
            programs[name] = program
            (path / f"{name}.json").write_text(json.dumps(program, indent=2) + "\n")
        selected = min(records, key=lambda r: (r["validation_teacher_mae_steps"], r["nodes"], r["candidate"]))
        chosen = programs[selected["candidate"]]
        (path / "selected_program.json").write_text(json.dumps(chosen, indent=2) + "\n")
        (path / "selected_program.txt").write_text(heuristic_text(chosen))
        (path / "candidates.json").write_text(json.dumps(records, indent=2) + "\n")
        selections[method] = selected
        print(f"Selected {method}: {selected['nodes']} nodes, validation teacher MAE {selected['validation_teacher_mae_steps']:.2f} steps.", flush=True)
    (folder / "selections.json").write_text(json.dumps(selections, indent=2) + "\n")
