"""Matched fixed-capacity policy extraction selected before test inspection."""

import json

import numpy as np
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from gamepl.players.sokoban_program import batch_scores, batch_tree, node_count, program_text

METHODS = ("board_tree", "move_tree", "squared_ensemble", "ranking_ensemble")


def export_tree(model, classifier=False):
    tree = model.tree_

    def visit(i):
        if tree.children_left[i] == tree.children_right[i]:
            if classifier:
                values = [0.] * 4
                for action, score in zip(model.classes_, tree.value[i][0]):
                    values[int(action)] = float(score)
                return {"value": values}
            return {"value": float(tree.value[i][0][0])}
        return {"feature": int(tree.feature[i]), "threshold": float(tree.threshold[i]),
                "left": visit(tree.children_left[i]), "right": visit(tree.children_right[i])}
    return visit(0)


def program(method, trees):
    return {"language_version": 1, "game": "sokoban", "method": method,
            "kind": "board_tree" if method == "board_tree" else "move_scores",
            "rate": .5 if method.endswith("ensemble") else 1., "trees": trees}


def candidates(method, data, labels, plan):
    train = data["split"] == "train"
    boards, x, legal = data["boards"][train], data["features"][train], data["legal"][train]
    labels = labels[train]
    if method == "board_tree":
        for depth in plan["board_depths"]:
            model = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(boards, labels)
            tree = export_tree(model, True)
            exported = batch_tree(tree, boards).argmax(axis=1)
            assert np.array_equal(exported, model.predict(boards)), "Board export mismatch."
            yield f"depth_{depth}", program(method, [tree])
        return
    target = np.eye(4)[labels]
    flat = x[legal]
    weights = np.repeat(1 / legal.sum(axis=1), legal.sum(axis=1))
    if method == "move_tree":
        for depth in plan["move_depths"]:
            model = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(flat, target[legal], sample_weight=weights)
            tree = export_tree(model)
            assert np.allclose(batch_tree(tree, flat), model.predict(flat), rtol=0, atol=1e-12)
            yield f"depth_{depth}", program(method, [tree])
        return
    for depth in plan["ensemble_depths"]:
        scores = np.zeros(legal.shape)
        trees = []
        for count in range(1, max(plan["ensemble_counts"]) + 1):
            if method == "squared_ensemble":
                residual = target - scores
            else:
                masked = np.where(legal, scores, -np.inf)
                probabilities = np.exp(masked - masked.max(axis=1, keepdims=True))
                probabilities /= probabilities.sum(axis=1, keepdims=True)
                residual = target - probabilities
            # Same features, examples, capacity, weight and rate for both ensemble objectives.
            model = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(flat, residual[legal], sample_weight=weights)
            tree = export_tree(model)
            assert np.allclose(batch_tree(tree, flat), model.predict(flat), rtol=0, atol=1e-12)
            scores += .5 * model.predict(x.reshape(-1, x.shape[-1])).reshape(legal.shape)
            trees.append(tree)
            if count in plan["ensemble_counts"]:
                yield f"depth_{depth}_trees_{count}", program(method, list(trees))


def extract(folder, data, labels, plan):
    validation = data["split"] == "validation"
    x, boards, legal = data["features"][validation], data["boards"][validation], data["legal"][validation]
    selections = {}
    for method in METHODS:
        path = folder / method
        path.mkdir()
        records, programs = [], {}
        for key, candidate in candidates(method, data, labels, plan):
            scores = batch_scores(candidate, x, boards)
            actions = np.where(legal, scores, -np.inf).argmax(axis=1)
            record = {"candidate": key, "nodes": sum(node_count(t) for t in candidate["trees"]),
                      "validation_agreement": float((actions == labels[validation]).mean())}
            records.append(record)
            programs[key] = candidate
            (path / f"{key}.json").write_text(json.dumps(candidate, indent=2) + "\n")
        selected = min(records, key=lambda r: (-r["validation_agreement"], r["nodes"], r["candidate"]))
        chosen = programs[selected["candidate"]]
        (path / "selected_program.json").write_text(json.dumps(chosen, indent=2) + "\n")
        (path / "selected_program.txt").write_text(program_text(chosen))
        (path / "candidate_comparison.json").write_text(json.dumps(records, indent=2) + "\n")
        selections[method] = selected
        print(f"Extracted {method}: {selected['nodes']} nodes, {selected['validation_agreement']:.1%} validation agreement.", flush=True)
    (folder / "selections.json").write_text(json.dumps(selections, indent=2) + "\n")
    return selections
