"""Post-hoc matched-capacity comparison of every saved objective candidate."""
import csv
import hashlib
import json
from pathlib import Path

from gamepl.players.program_player import ProgramPlayer
from gamepl.research.dataset import reachable_boards
from gamepl.research.verification import analyze_board, trace_against_perfect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'reports/cross_game/data/tictactoe_controlled.json'


def main():
    with (OUT.parent / 'action_objective_pairs.csv').open() as f:
        pairs = [r for r in csv.DictReader(f) if r['condition'] == 'tic_tac_toe']
    boards = reachable_boards()
    facts = [(b, analyze_board(b)) for b in boards]
    result = []
    for pair in pairs:
        item = dict(seed=int(pair['seed']), capacity=pair['capacity'],
                    validation_delta_pp=float(pair['ranking_minus_squared_validation_pp']))
        for method in ('squared_error_ensemble', 'ranking_ensemble'):
            path = ROOT / 'outputs/tic_tac_toe/first_run' / f"teacher_seed_{pair['seed']}" / '03_readable_policies' / method / 'candidates' / (pair['capacity'] + '.json')
            player = ProgramPlayer(json.loads(path.read_text()))
            errors = sum(f['values'][player(b)] < f['best'] for b, f in facts)
            # Historical trace API retains deterministic fixed-minimax behavior.
            traces = [trace_against_perfect(player, starts) for starts in (True, False)]
            item[method] = dict(source=str(path.relative_to(ROOT)),
                sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                exhaustive_outcome_errors=errors, fixed_opponent_traces=traces)
        result.append(item)
    OUT.write_text(json.dumps(dict(scope='Descriptive post-hoc matched candidates; no refit or selection',
        boards=len(boards), matched_pairs=result), indent=2) + '\n')
    print(f'Saved {len(result)} matched pairs to {OUT}')


if __name__ == '__main__':
    main()
