"""Specification-guided leaf repair with strict finite-domain refinement.

All supplied boards are synthesis constraints, not a held-out test set.
The result is a normal JSON tree: it performs no runtime minimax lookup.
"""
from copy import deepcopy

from gamepl.players.program_player import tree_result
from gamepl.research.features import board_features
from gamepl.research.verification import analyze_board


def repair_tree(tree, boards):
    constraints = [(board_features(b, 'board_tactics'), analyze_board(b)) for b in boards]
    log = []

    def leaf_action(node, facts):
        return max(facts['moves'], key=lambda m: node['move_preferences'][m])

    def refine(node, rows):
        if not rows:
            return deepcopy(node)
        if 'feature' in node:
            left, right = [], []
            for x, f in rows:
                (left if x[node['feature']] <= node['threshold'] else right).append((x, f))
            return dict(feature=node['feature'], threshold=node['threshold'],
                        left=refine(node['left'], left), right=refine(node['right'], right))
        bad = sum(f['values'][leaf_action(node, f)] < f['best'] for _, f in rows)
        if not bad:
            return deepcopy(node)
        allowed = [{m for m in f['moves'] if f['values'][m] == f['best']} for _, f in rows]
        common = set.intersection(*allowed)
        if common:
            action = min(common)
            log.append(dict(constraints=len(rows), failing_before=bad, replacement_action=action))
            return {'move_preferences': [float(m == action) for m in range(9)]}
        # Raw coordinates distinguish every two boards; a strict split always
        # exists when a common action is absent. Choose a balanced partition.
        options = []
        for index in range(9):
            for threshold in (-0.5, 0.5):
                left = [(x, f) for x, f in rows if x[index] <= threshold]
                right = [(x, f) for x, f in rows if x[index] > threshold]
                if left and right:
                    options.append((abs(len(left) - len(right)), index, threshold, left, right))
        if not options:
            raise ValueError('Inconsistent or indistinguishable specification constraints')
        _, index, threshold, left, right = min(options, key=lambda item: item[:3])
        return dict(feature=index, threshold=threshold,
                    left=refine(node, left), right=refine(node, right))

    return refine(tree, constraints), log
