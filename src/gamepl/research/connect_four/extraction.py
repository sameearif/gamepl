"""Transfer baselines selected by validation imitation, never test performance."""

import numpy as np
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from gamepl.games.connect_four import legal_moves
from gamepl.players.connect_four_program import ProgramPlayer, node_count, program_text
from gamepl.research.connect_four.dataset import load_examples
from gamepl.research.connect_four.features import move_features
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, load_plan, read_json, require, stage, write_json, write_table,
)

METHODS = {"board_cells": "Board-cell tree (control)", "move_tactics": "Shared tactical move tree",
           "squared_error_ensemble": "Squared-error move ensemble",
           "ranking_ensemble": "Ranking move ensemble (comparison)"}


def export_tree(model, classifier=False):
    tree = model.tree_

    def visit(index):
        if tree.children_left[index] == tree.children_right[index]:
            if not classifier:
                return {"score": float(tree.value[index][0][0])}
            scores = [0.] * 7
            for column, score in zip(model.classes_, tree.value[index][0]):
                scores[int(column)] = float(score)
            return {"preferences": scores}
        return {"feature": int(tree.feature[index]), "threshold": float(tree.threshold[index]),
                "left": visit(tree.children_left[index]), "right": visit(tree.children_right[index])}
    return visit(0)


def make_program(method, trees):
    return {"language_version": 1, "game": "connect_four", "name": METHODS[method],
            "method": method, "kind": "board_tree" if method == "board_cells" else "move_scores",
            "rate": 0.5 if method.endswith("ensemble") else 1., "trees": trees}


def ranking_residual(scores, labels, groups):
    result = np.zeros_like(scores)
    for start, end in groups:
        values = scores[start:end]
        probabilities = np.exp(values - values.max())
        probabilities /= probabilities.sum()
        result[start:end] = labels[start:end] - probabilities
    return result


def candidates(method, rows, plan):
    if method == "board_cells":
        for depth in plan["board_depths"]:
            model = DecisionTreeClassifier(max_depth=depth, random_state=42).fit(
                [row["board"] for row in rows], [row["move"] for row in rows])
            yield f"depth_{depth}", depth, make_program(method, [export_tree(model, True)])
        return
    features, targets, weights, groups = [], [], [], []
    for row in rows:
        start = len(targets)
        moves = legal_moves(row["board"])
        for move in moves:
            features.append(move_features(row["board"], move))
            targets.append(float(move == row["move"]))
            weights.append(1 / len(moves))
        groups.append((start, len(targets)))
    features, targets = np.asarray(features), np.asarray(targets)
    if method == "move_tactics":
        for depth in plan["move_depths"]:
            model = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(features, targets, sample_weight=weights)
            yield f"depth_{depth}", depth, make_program(method, [export_tree(model)])
        return
    for depth in plan["ensemble_depths"]:
        scores, trees = np.zeros(len(targets)), []
        for count in range(1, max(plan["ensemble_stages"]) + 1):
            residual = ranking_residual(scores, targets, groups) if method == "ranking_ensemble" else targets - scores
            model = DecisionTreeRegressor(max_depth=depth, random_state=42).fit(features, residual)
            scores += plan["boosting_rate"] * model.predict(features)
            trees.append(export_tree(model))
            if count in plan["ensemble_stages"]:
                yield f"depth_{depth}_trees_{count}", depth, make_program(method, list(trees))


def agreement(player, rows):
    return sum(player(row["board"]) == row["move"] for row in rows) / len(rows)


def extract(arguments):
    root, plan = load_plan(arguments.run)
    for seed in plan["teacher_seeds"]:
        if plan.get("prepared_benchmark"):
            from gamepl.research.connect_four.quality import ensure_quality
            ensure_quality(root, seed, plan)
        dataset = require(stage(root, seed, "collect"))
        folder = stage(root, seed, "extract")
        if not begin(folder, {"dataset": file_hash(dataset / "stage_complete.json"), "plan": plan}):
            continue
        splits, selections = load_examples(dataset), {}
        for method, title in METHODS.items():
            method_folder = folder / method
            candidate_folder = method_folder / "candidates"
            candidate_folder.mkdir(parents=True)
            records = []
            for key, depth, program in candidates(method, splits["training"], plan):
                player = ProgramPlayer(program)
                record = {"candidate": key, "depth": depth, "trees": len(program["trees"]),
                          "nodes": sum(node_count(tree) for tree in program["trees"]),
                          "validation_agreement": agreement(player, splits["validation"])}
                records.append(record)
                write_json(candidate_folder / f"{key}.json", program)
                (candidate_folder / f"{key}.txt").write_text(program_text(program))
            selected = min(records, key=lambda row: (-row["validation_agreement"], row["nodes"], row["candidate"]))
            program = read_json(candidate_folder / f"{selected['candidate']}.json")
            write_json(method_folder / "selected_program.json", program)
            (method_folder / "selected_program.txt").write_text(program_text(program))
            write_json(method_folder / "extraction_details.json", {"selected": selected, "candidates": records})
            write_table(method_folder / "candidate_comparison.csv", [{
                "Candidate": row["candidate"], "Maximum depth": row["depth"], "Trees": row["trees"],
                "Total nodes": row["nodes"], "Validation agreement": f"{row['validation_agreement']:.2%}"}
                for row in records])
            (method_folder / "selection_summary.md").write_text(
                f"# {title}\n\nSelected {selected['candidate']}: {selected['nodes']} nodes, "
                f"{selected['validation_agreement']:.2%} validation agreement.\n\n"
                "Selection uses validation agreement, then total nodes, then candidate name. "
                "No refitting or test-based selection. Node count excludes feature and aggregation code.\n")
            selections[method] = selected
            print(f"Teacher {seed} | {title}: {selected['validation_agreement']:.1%}, {selected['nodes']} nodes.", flush=True)
        write_json(folder / "selected_methods.json", selections)
        finish(folder)
