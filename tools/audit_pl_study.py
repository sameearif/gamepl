"""Independent bottom-up oracle and exhaustive adversarial reachability audit."""
from functools import cache
import hashlib
import json
from pathlib import Path

from gamepl.games.tic_tac_toe import (EMPTY_BOARD, finished, legal_moves, place_mark, rival_view, winner)
from gamepl.players.program_player import ProgramPlayer
from gamepl.research.dataset import reachable_boards
from gamepl.research.verification import analyze_board

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'outputs/tic_tac_toe/pl_study'


def bottom_up_values(boards):
    # Different evaluation order from cached recursive minimax. Winner detection
    # and the game transition implementation remain shared trusted components.
    values = {}
    q = {}
    for board in sorted(boards, key=lambda b:sum(c == 0 for c in b)):
        actions = {}
        for action in legal_moves(board):
            child = place_mark(board, action)
            if winner(child) == 1:
                actions[action] = 1
            elif finished(child):
                actions[action] = 0
            else:
                actions[action] = -values[rival_view(child)]
        values[board] = max(actions.values())
        q[board] = actions
    return q


def adversarial_outcomes(player):
    @cache
    def solve(board, learner_turn):
        if winner(board):
            return winner(board)
        if finished(board):
            return 0
        if learner_turn:
            return solve(place_mark(board,player(board),1),False)
        return min(solve(place_mark(board,m,-1),True) for m in legal_moves(board))
    return [solve(EMPTY_BOARD,True),solve(EMPTY_BOARD,False)]


def main():
    boards = reachable_boards()
    q = bottom_up_values(boards)
    disagreements = sum(q[b] != analyze_board(b)['values'] for b in boards)
    if disagreements:
        raise ValueError('Independent oracle disagreement')
    results = json.loads((OUT / 'results.json').read_text())
    audits = []
    for row in results['candidates'] + results['repairs']:
        path = OUT / row['path']
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']
        program = json.loads(path.read_text())
        player = ProgramPlayer(program)
        errors = sum(q[b][player(b)] != max(q[b].values()) for b in boards)
        assert errors == row['exhaustive_outcome_errors']
        worst = adversarial_outcomes(player)
        if 'original_nodes' in row:
            assert errors == 0 and worst == [0,0]
        audits.append(dict(path=row['path'],outcome_errors=errors,
                           worst_case_outcome_X_O=worst))
    audit = dict(boards=len(boards),oracle_disagreements=disagreements,policies=audits,
        scope='Exhaustive game graph from both initial seats; shared rules, independent bottom-up minimax evaluation')
    (OUT / 'independent_audit.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(f'Independent oracle agrees on {len(boards)} boards; audited {len(audits)} policies.')


if __name__ == '__main__':
    main()
