"""Symmetry-group splits, supervised values, and readable value distillation."""

from dataclasses import asdict
import json
import random

import numpy as np
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.tree import DecisionTreeRegressor
import torch

from gamepl.games.chess import canonical_id, from_id
from gamepl.players.chess_players import (ChessNetwork, NeuralValue, features, program_text, program_values)

METHODS = ("board_value_tree", "geometry_value_tree", "squared_value_ensemble", "absolute_value_ensemble")


def prepare(folder, table, plan):
    representatives = sorted({canonical_id(from_id(int(i))) for i in np.flatnonzero(table.dtm != -2)})
    shuffled = list(representatives)
    random.Random(plan["split_seed"]).shuffle(shuffled)
    train_end, val_end = int(.7 * len(shuffled)), int(.85 * len(shuffled))
    splits = {i: "train" if j < train_end else "validation" if j < val_end else "test" for j, i in enumerate(shuffled)}
    x, targets, labels, cases = [], [], [], []
    for i in representatives:
        s = from_id(i)
        x.append(features(s))
        targets.append(table.value(s) / 32)
        labels.append(splits[i])
    np.savez_compressed(folder / "examples.npz", x=np.asarray(x), target=np.asarray(targets, dtype=np.float32),
                        split=np.asarray(labels), ids=np.asarray(representatives))
    for split, seed in (("validation", plan["validation_case_seed"]), ("test", plan["test_case_seed"])):
        rng = random.Random(seed)
        selected = []
        for lo, hi in ((1, 8), (9, 16), (17, 24), (25, 40)):
            eligible = [i for i in representatives if i % 2 == 0 and splits[i] == split and lo <= table.dtm[i] <= hi]
            if len(eligible) < plan["cases_per_distance_band"]:
                raise ValueError("Not enough endgame starts in a fixed distance band.")
            selected.extend(rng.sample(eligible, plan["cases_per_distance_band"]))
        cases.extend({"split": split, "state": asdict(from_id(i)), "id": i, "dtm": int(table.dtm[i])} for i in selected)
    (folder / "cases.json").write_text(json.dumps(cases, indent=2) + "\n")
    (folder / "split_summary.json").write_text(json.dumps({"canonical_groups": len(representatives),
        "states_per_split": {s: labels.count(s) for s in ("train", "validation", "test")},
        "split_rule": "one D4 representative per legal group; 70/15/15 seeded group split",
        "caveat": "Rollout transitions can cross state-split groups; this is not a whole-trajectory holdout."}, indent=2) + "\n")


def train(folder, data, plan, seed):
    torch.set_num_threads(2)
    torch.manual_seed(seed)
    train, val = data["split"] == "train", data["split"] == "validation"
    x, y = torch.from_numpy(data["x"][train]), torch.from_numpy(data["target"][train])
    network = ChessNetwork()
    optimizer = torch.optim.Adam(network.parameters(), lr=plan["learning_rate"])
    rng, history, best = torch.Generator().manual_seed(seed), [], float("inf")
    for epoch in range(1, plan["epochs"] + 1):
        total = 0.
        for indices in torch.randperm(len(x), generator=rng).split(plan["batch_size"]):
            loss = torch.nn.functional.smooth_l1_loss(network(x[indices]), y[indices])
            if not torch.isfinite(loss):
                raise ValueError("Nonfinite Chess training loss.")
            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(network.parameters(), 5.)
            optimizer.step()
            total += float(loss.detach()) * len(indices)
        accuracy = float(np.abs(NeuralValue(network).batch(data["x"][val]) - data["target"][val]).mean() * 32)
        history.append({"epoch": epoch, "training_huber_loss": total / len(x), "validation_mae_plies": accuracy})
        if accuracy < best:
            best, best_epoch = accuracy, epoch
            best_state = {k: v.detach().clone() for k, v in network.state_dict().items()}
        if epoch == 1 or epoch % 20 == 0:
            print(f"KRK teacher {seed}: epoch {epoch}/{plan['epochs']}, validation MAE {accuracy:.2f} plies.", flush=True)
    if not history[-1]["training_huber_loss"] < history[0]["training_huber_loss"]:
        raise ValueError("Chess model failed to reduce training loss.")
    torch.save({"architecture": "krk_214_128_128_value_v1", "state_dict": best_state,
                "seed": seed, "selected_epoch": best_epoch}, folder / "policy.pt")
    network.load_state_dict(best_state)
    assert np.array_equal(NeuralValue(network).batch(data["x"][train][:64]), NeuralValue.load(folder / "policy.pt").batch(data["x"][train][:64]))
    (folder / "history.json").write_text(json.dumps(history, indent=2) + "\n")
    (folder / "summary.json").write_text(json.dumps({"seed": seed, "selected_epoch": best_epoch,
        "validation_mae_plies": best, "checkpoint_roundtrip_exact": True,
        "method": "exact_DTM_supervised_value_with_48_ply_draw_penalty"}, indent=2) + "\n")


def export_tree(model):
    t = model.tree_
    def visit(i):
        if t.children_left[i] == t.children_right[i]:
            return {"value": float(t.value[i][0][0])}
        return {"feature": int(t.feature[i]), "threshold": float(t.threshold[i]),
                "left": visit(t.children_left[i]), "right": visit(t.children_right[i])}
    return visit(0)


def nodes(tree):
    return 1 if "feature" not in tree else 1 + nodes(tree["left"]) + nodes(tree["right"])


def candidates(method, x, target, plan):
    if method.endswith("tree"):
        for depth in plan["tree_depths"]:
            fitted = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(x, target)
            yield f"depth_{depth}", fitted, [export_tree(fitted)], 1.
        return
    loss = "squared_error" if method == "squared_value_ensemble" else "absolute_error"
    for depth in plan["ensemble_depths"]:
        for count in plan["ensemble_counts"]:
            rate = plan["ensemble_rate"]
            fitted = GradientBoostingRegressor(loss=loss, max_depth=depth, n_estimators=count,
                learning_rate=rate, random_state=42).fit(x, target)
            trees = [{"value": float(np.asarray(fitted.init_.constant_).ravel()[0]) / rate}]
            trees += [export_tree(model[0]) for model in fitted.estimators_]
            yield f"depth_{depth}_trees_{count}", fitted, trees, rate


def extract(folder, teacher, data, plan):
    model = NeuralValue.load(teacher)
    training = np.flatnonzero(data["split"] == "train")
    indices = np.random.default_rng(plan["distillation_seed"]).choice(training, min(len(training), plan["distillation_states"]), replace=False)
    validation = data["split"] == "validation"
    targets = model.batch(data["x"][indices])
    val_targets = model.batch(data["x"][validation])
    selections = {}
    for method in METHODS:
        path = folder / method
        path.mkdir()
        mode = "board" if method == "board_value_tree" else "geometry"
        x = np.column_stack((data["x"][indices, :192], data["x"][indices, 198])) if mode == "board" else data["x"][indices, 192:]
        records, programs = [], {}
        for name, fitted, trees, rate in candidates(method, x, targets, plan):
            program = {"language_version": 1, "game": "chess_krk_value", "method": method,
                       "input": mode, "rate": rate, "trees": trees}
            if not np.allclose(program_values(program, data["x"][indices]), fitted.predict(x), rtol=0, atol=1e-10):
                raise ValueError("Chess export changed fitted values.")
            record = {"candidate": name, "nodes": sum(nodes(t) for t in trees),
                "validation_teacher_mae_plies": float(np.abs(program_values(program, data["x"][validation]) - val_targets).mean() * 32)}
            records.append(record)
            programs[name] = program
            (path / f"{name}.json").write_text(json.dumps(program, indent=2) + "\n")
        selected = min(records, key=lambda r: (r["validation_teacher_mae_plies"], r["nodes"], r["candidate"]))
        chosen = programs[selected["candidate"]]
        (path / "selected_program.json").write_text(json.dumps(chosen, indent=2) + "\n")
        (path / "selected_program.txt").write_text(program_text(chosen))
        (path / "candidates.json").write_text(json.dumps(records, indent=2) + "\n")
        selections[method] = selected
        print(f"KRK {method}: {selected['nodes']} nodes, validation teacher MAE {selected['validation_teacher_mae_plies']:.2f} plies.", flush=True)
    (folder / "selections.json").write_text(json.dumps(selections, indent=2) + "\n")
