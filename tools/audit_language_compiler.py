"""Exhaustive post-hoc compiler audit; does not retrain or select policies."""
import hashlib
import json
from pathlib import Path

from gamepl.games.tic_tac_toe import legal_moves
from gamepl.language.compiler import compile_tree, simplify_tree
from gamepl.players.program_player import ProgramPlayer, node_count, tree_result
from gamepl.research.dataset import reachable_boards
from gamepl.research.features import board_features, feature_names, move_features

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/cross_game/language_audit'


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    boards = reachable_boards()
    rows = []
    for path in sorted((ROOT / 'outputs/tic_tac_toe/first_run').glob(
            'teacher_seed_*/03_readable_policies/*/selected_program.json')):
        program = json.loads(path.read_text())
        vector = program['kind'] == 'board_decision_tree'
        kind = 'preferences' if vector else 'scalar'
        dimension = len(feature_names(program['features']))
        trees = program['trees']
        simplified = [simplify_tree(t, dimension, kind) for t in trees]
        compiled = [compile_tree(t, dimension, kind) for t in trees]
        optimized = [compile_tree(t, dimension, kind) for t in simplified]
        key = path.parts[-4] + '_' + path.parts[-2]
        for i, (_, source) in enumerate(optimized):
            (OUT / f'{key}_tree_{i}.py').write_text(source)
        calls = mismatches = action_mismatches = 0
        original = ProgramPlayer(program)
        for board in boards:
            candidates = legal_moves(board)
            scores = []
            for move in ([None] if vector else candidates):
                features = (board_features(board, program['features']) if vector else
                            move_features(board, move, program['features']))
                values = []
                for tree, (run, _), (opt, _) in zip(trees, compiled, optimized):
                    reference = tree_result(tree, features)[
                        'move_preferences' if vector else 'score']
                    a, b = run(features), opt(features)
                    calls += 1
                    mismatches += repr(reference) != repr(a) or repr(reference) != repr(b)
                    values.append(b)
                if vector:
                    scores = values[0]
                else:
                    scores.append(program['learning_rate'] * sum(values))
            chosen = (max(candidates, key=lambda m: scores[m]) if vector else
                      candidates[max(range(len(candidates)), key=lambda i: scores[i])])
            action_mismatches += chosen != original(board)
        rows.append(dict(source=str(path.relative_to(ROOT)),
            source_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            boards=len(boards), tree_evaluations=calls, value_mismatches=mismatches,
            action_mismatches=action_mismatches,
            original_nodes=sum(map(node_count, trees)),
            simplified_nodes=sum(map(node_count, simplified))))
    if len(rows) != 18:
        raise ValueError(f'Expected 18 saved policies, found {len(rows)}')
    result = dict(scope='Post-hoc exhaustive Tic-tac-toe compiler audit; no new model selection',
                  policies=rows, total_tree_evaluations=sum(r['tree_evaluations'] for r in rows),
                  total_board_policy_pairs=sum(r['boards'] for r in rows),
                  mismatches=sum(r['value_mismatches'] + r['action_mismatches'] for r in rows))
    (OUT / 'audit.json').write_text(json.dumps(result, indent=2) + '\n')
    if result['mismatches']:
        raise ValueError('Compiler equivalence failed')
    print(json.dumps({k: v for k, v in result.items() if k != 'policies'}, indent=2))


if __name__ == '__main__':
    main()
