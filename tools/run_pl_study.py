"""Fit fixed-grid offline baselines, audit, then finite-domain specification repair."""
import argparse
import csv
import hashlib
import json
import shutil
from pathlib import Path

import numpy as np
import torch
from sklearn.tree import DecisionTreeClassifier

from gamepl.language.compiler import compile_tree
from gamepl.players.neural_player import NeuralPlayer
from gamepl.players.program_player import ProgramPlayer, node_count
from gamepl.research.dataset import load_examples, reachable_boards
from gamepl.research.extraction import export_tree, make_program
from gamepl.research.features import board_features
from gamepl.research.pl_study.repair import repair_tree
from gamepl.research.verification import analyze_board, trace_against_perfect

ROOT = Path(__file__).resolve().parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + '\n')


def audit(program, facts):
    player = ProgramPlayer(program)
    errors = sum(f['values'][player(b)] < f['best'] for b, f in facts)
    traces = [trace_against_perfect(player, first) for first in (True, False)]
    return dict(exhaustive_outcome_errors=errors,
                fixed_seat_losses=sum(t['reward'] == -1 for t in traces), traces=traces)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'outputs/tic_tac_toe/pl_study')
    args = parser.parse_args()
    out = args.output
    if (out / 'results.json').exists():
        raise ValueError('Completed run exists; use a new --output directory')
    protocol_path = ROOT / 'outputs/tic_tac_toe/pl_study/protocol.json'
    protocol = json.loads(protocol_path.read_text())
    if not (out / 'protocol.json').exists():
        out.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(protocol_path, out / 'protocol.json')
    all_boards = reachable_boards()
    facts = [(b, analyze_board(b)) for b in all_boards]
    candidates, selected, repairs, inputs = [], [], [], []
    for seed in protocol['teacher_seeds']:
        base = ROOT / f'outputs/tic_tac_toe/first_run/teacher_seed_{seed}'
        splits = load_examples(base / '02_teacher_examples')
        checkpoint = base / '01_neural_training/trained_neural_policy.pt'
        inputs.append(dict(seed=seed, checkpoint_sha256=sha(checkpoint),
            data={name:sha(base / '02_teacher_examples' / filename) for name, filename in
                  [('train','training_examples.csv'),('validation','validation_examples.csv'),('test','test_examples.csv')]}))
        teacher = NeuralPlayer.load(checkpoint, 'cpu')
        train = splits['training']
        boards = [tuple(r['board']) for r in train]
        features = np.asarray([board_features(b,'board_tactics') for b in boards])
        labels = np.asarray([r['move'] for r in train])
        with torch.no_grad():
            q = teacher.network(torch.tensor(boards,dtype=torch.float32)).numpy()
        weights = dict(uniform=np.ones(len(boards)),
            neural_q_spread=np.asarray([1+max(row[list(analyze_board(b)['moves'])])-min(row[list(analyze_board(b)['moves'])]) for row,b in zip(q,boards)]),
            exact_value_spread_privileged=np.asarray([1+max(analyze_board(b)['values'].values())-min(analyze_board(b)['values'].values()) for b in boards],dtype=float))
        for method, w in weights.items():
            choices = []
            for depth in protocol['depths']:
                model = DecisionTreeClassifier(max_depth=depth,random_state=seed)
                model.fit(features,labels,sample_weight=w/w.mean())
                program = make_program('board_tactics',[export_tree(model,classifier=True)])
                player = ProgramPlayer(program)
                fidelity = {name:sum(player(r['board'])==r['move'] for r in rows)/len(rows) for name,rows in splits.items()}
                path = out / f'seed_{seed}/{method}/depth_{depth}.json'
                write(path,program)
                row = dict(seed=seed,method=method,depth=depth,nodes=node_count(program['trees'][0]),
                           fidelity=fidelity,path=str(path.relative_to(out)),sha256=sha(path))
                # Selection key below cannot inspect exhaustive/test metrics.
                choices.append((row,program))
            chosen, chosen_program = min(choices,key=lambda item:(-item[0]['fidelity']['validation'],item[0]['nodes'],item[0]['depth']))
            selected.append(dict(seed=seed,method=method,path=chosen['path']))
            for row, program in choices:
                row.update(audit(program,facts)); candidates.append(row)
            print(f'Seed {seed}, {method}: selected depth {chosen["depth"]}',flush=True)
            if method == 'uniform':
                repaired, changes = repair_tree(chosen_program['trees'][0],all_boards)
                program = dict(chosen_program,trees=[repaired],name='Finite-domain specification-repaired policy')
                path = out / f'seed_{seed}/repaired.json'; write(path,program)
                metrics = audit(program,facts)
                if metrics['exhaustive_outcome_errors']:
                    raise ValueError('Repair failed specification')
                run, source = compile_tree(repaired,45,'preferences')
                compiled_mismatches = 0
                for b,f in facts:
                    scores = run(board_features(b,'board_tactics'))
                    choice = max(f['moves'],key=lambda m:scores[m])
                    compiled_mismatches += choice != ProgramPlayer(program)(b)
                if compiled_mismatches:
                    raise ValueError('Repaired compilation mismatch')
                (out / f'seed_{seed}/repaired.py').write_text(source)
                repairs.append(dict(seed=seed,path=str(path.relative_to(out)),sha256=sha(path),
                    original_nodes=chosen['nodes'],nodes=node_count(repaired),
                    changes=changes,compiled_action_mismatches=compiled_mismatches,
                    fidelity={name:sum(ProgramPlayer(program)(r['board'])==r['move'] for r in rows)/len(rows) for name,rows in splits.items()},**metrics))
    write(out / 'results.json',dict(protocol_sha256=sha(out/'protocol.json'),inputs=inputs,
        boards=len(all_boards),candidates=candidates,selected=selected,repairs=repairs,
        limitations='Historical split exposed; repair uses the complete finite specification domain, not held-out data. Offline weighting is not VIPER.'))
    print(f'Completed {len(candidates)} candidate audits and {len(repairs)} repairs.')


if __name__ == '__main__':
    main()
