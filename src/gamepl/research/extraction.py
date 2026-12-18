"""Six named baselines, all selected using validation agreement only."""

import numpy as np
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

from gamepl.games.tic_tac_toe import legal_moves
from gamepl.players.program_player import ProgramPlayer, program_size, program_text
from gamepl.research.dataset import load_examples
from gamepl.research.features import board_features, move_features
from gamepl.research.output_files import (
    begin_stage, file_hash, finish_stage, load_plan, read_json, require_stage,
    stage_folder, write_json, write_table,
)

METHODS = {
    "board_cells": "Board tree: cell values",
    "board_tactics": "Board tree: tactical features",
    "move_tactics": "Move-scoring tree: basic tactics",
    "move_after_effects": "Move-scoring tree: after-move threats",
    "squared_error_ensemble": "Tree ensemble: squared-error objective",
    "ranking_ensemble": "Tree ensemble: ranking objective",
}
BOARD_DEPTHS = [2, 4, 6, 8, 10, 12, 16]
MOVE_DEPTHS = [1, 2, 3, 4, 5, 6, 8]
ENSEMBLE_DEPTHS = [1, 2, 3]
ENSEMBLE_STAGES = [1, 5, 10, 20]


def export_tree(model, classifier=False):
    tree = model.tree_

    def visit(node):
        if tree.children_left[node] == tree.children_right[node]:
            if not classifier:
                return {"score": float(tree.value[node][0][0])}
            preferences = [0.0] * 9
            for move, score in zip(model.classes_, tree.value[node][0]):
                preferences[int(move)] = float(score)
            return {"move_preferences": preferences}
        return {"feature": int(tree.feature[node]), "threshold": float(tree.threshold[node]),
                "left": visit(tree.children_left[node]), "right": visit(tree.children_right[node])}

    return visit(0)


def make_program(method, trees):
    board_method = method.startswith("board_")
    mode = "move_after_effects" if method.endswith("ensemble") else method
    return {"language_version": 1, "name": METHODS[method], "method": method,
            "kind": "board_decision_tree" if board_method else "move_scoring_program",
            "features": mode, "learning_rate": 0.5 if method.endswith("ensemble") else 1.0,
            "trees": trees}


def imitation_metrics(player, rows):
    matches, raw_matches, illegal, fallback = 0, 0, 0, 0
    board_method = player.program["kind"] == "board_decision_tree"
    for row in rows:
        board, label = row["board"], row["move"]
        matches += player(board) == label
        if board_method:
            scores = player.scores(board)
            raw_move = max(range(9), key=lambda move: scores[move])
            raw_matches += raw_move == label
            illegal += raw_move not in legal_moves(board)
            fallback += all(scores[move] == 0 for move in legal_moves(board))
    return {"boards": len(rows), "agreement": matches / len(rows),
            "raw_agreement": raw_matches / len(rows) if board_method else None,
            "raw_illegal_choices": illegal if board_method else None,
            "zero_support_fallbacks": fallback if board_method else None}


def move_training_examples(rows):
    features, labels, weights, groups = [], [], [], []
    for row in rows:
        start = len(features)
        moves = legal_moves(row["board"])
        for move in moves:
            features.append((row["board"], move))
            labels.append(float(move == row["move"]))
            weights.append(1 / len(moves))
        groups.append((start, len(features)))
    return features, np.asarray(labels), np.asarray(weights), groups


def ranking_residual(scores, labels, groups):
    """Negative gradient of summed per-board softmax cross entropy."""
    residual = np.zeros_like(scores)
    for start, end in groups:
        logits = scores[start:end]
        probabilities = np.exp(logits - logits.max())
        probabilities /= probabilities.sum()
        residual[start:end] = labels[start:end] - probabilities
    return residual


def candidate_programs(method, rows, seed):
    if method.startswith("board_"):
        features = [board_features(row["board"], method) for row in rows]
        labels = [row["move"] for row in rows]
        for depth in BOARD_DEPTHS:
            model = DecisionTreeClassifier(max_depth=depth, random_state=seed).fit(features, labels)
            yield f"depth_{depth}", depth, make_program(method, [export_tree(model, classifier=True)])
        return
    pairs, labels, weights, groups = move_training_examples(rows)
    mode = "move_after_effects" if method.endswith("ensemble") else method
    features = np.asarray([move_features(board, move, mode) for board, move in pairs])
    if not method.endswith("ensemble"):
        for depth in MOVE_DEPTHS:
            model = DecisionTreeRegressor(max_depth=depth, random_state=seed)
            model.fit(features, labels, sample_weight=weights)
            yield f"depth_{depth}", depth, make_program(method, [export_tree(model)])
        return
    for depth in ENSEMBLE_DEPTHS:
        scores = np.zeros(len(labels))
        trees = []
        for stage in range(1, max(ENSEMBLE_STAGES) + 1):
            residual = (ranking_residual(scores, labels, groups) if method == "ranking_ensemble"
                        else labels - scores)
            model = DecisionTreeRegressor(max_depth=depth, random_state=seed).fit(features, residual)
            scores += 0.5 * model.predict(features)
            trees.append(export_tree(model))
            if stage in ENSEMBLE_STAGES:
                yield f"depth_{depth}_trees_{stage}", depth, make_program(method, list(trees))


def extract_programs(arguments):
    root, plan = load_plan(arguments.run)
    for seed in plan["teacher_seeds"]:
        dataset = require_stage(root, seed, "collect")
        folder = stage_folder(root, seed, "extract")
        inputs = {"dataset_sha256": file_hash(dataset / "dataset_details.json"),
                  "methods": list(METHODS), "selection": "validation agreement, then nodes, then candidate name",
                  "extraction_seed": plan["extraction_seed"], "test_used_for_selection": False}
        if not begin_stage(folder, inputs):
            continue
        splits = load_examples(dataset)
        selections = {}
        for method, title in METHODS.items():
            method_folder = folder / method
            candidates_folder = method_folder / "candidates"
            candidates_folder.mkdir(parents=True)
            candidates = []
            for key, depth, program in candidate_programs(method, splits["training"], plan["extraction_seed"]):
                player = ProgramPlayer(program)
                record = {"candidate": key, "depth_limit": depth, "trees": len(program["trees"]),
                          "nodes": program_size(program),
                          "training": imitation_metrics(player, splits["training"]),
                          "validation": imitation_metrics(player, splits["validation"])}
                candidates.append(record)
                write_json(candidates_folder / f"{key}.json", program)
                (candidates_folder / f"{key}.txt").write_text(program_text(program))
            selected = min(candidates, key=lambda candidate: (
                -candidate["validation"]["agreement"], candidate["nodes"], candidate["candidate"]))
            program = read_json(candidates_folder / f"{selected['candidate']}.json")
            write_json(method_folder / "selected_program.json", program)
            (method_folder / "selected_program.txt").write_text(program_text(program))
            write_json(method_folder / "extraction_details.json", {"selected": selected, "candidates": candidates})
            write_table(method_folder / "candidate_comparison.csv", [{
                "Candidate": candidate["candidate"], "Maximum tree depth": candidate["depth_limit"],
                "Trees": candidate["trees"], "Total nodes": candidate["nodes"],
                "Training agreement": f"{candidate['training']['agreement']:.2%}",
                "Validation agreement": f"{candidate['validation']['agreement']:.2%}",
                "Raw illegal validation choices": candidate["validation"]["raw_illegal_choices"],
            } for candidate in candidates])
            (method_folder / "selection_summary.md").write_text(
                f"# {title}\n\nSelected **{selected['candidate']}** with **{selected['nodes']} nodes** "
                f"and **{selected['validation']['agreement']:.2%} validation agreement**.\n\n"
                "Selection maximizes validation agreement, then prefers fewer total nodes. "
                "The test split is not used for selection. Agreement includes legal-action filtering. "
                "Node counts exclude feature definitions, legal-move enumeration, and score aggregation.\n"
            )
            selections[method] = selected
            print(f"Teacher {seed} | {title}: {selected['validation']['agreement']:.1%} agreement, {selected['nodes']} nodes.", flush=True)
        write_json(folder / "selected_methods.json", selections)
        finish_stage(folder)
