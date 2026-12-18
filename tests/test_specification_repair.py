from copy import deepcopy

from gamepl.players.program_player import ProgramPlayer
from gamepl.research.dataset import reachable_boards
from gamepl.research.extraction import make_program
from gamepl.research.pl_study.repair import repair_tree
from gamepl.research.verification import analyze_board


def test_leaf_refinement_satisfies_conflicting_finite_constraints():
    boards = reachable_boards()[:200]
    tree = {'move_preferences': [1.] + [0.] * 8}
    before = deepcopy(tree)
    repaired, log = repair_tree(tree, boards)
    player = ProgramPlayer(make_program('board_tactics',[repaired]))
    assert tree == before
    assert log
    assert 'feature' in repaired
    for b in boards:
        facts = analyze_board(b)
        assert facts['values'][player(b)] == facts['best']


def test_satisfied_tree_and_empty_regions_are_unchanged():
    board = reachable_boards()[0]
    facts = analyze_board(board)
    action = next(m for m in facts['moves'] if facts['values'][m] == facts['best'])
    tree = {'move_preferences': [float(m == action) for m in range(9)]}
    assert repair_tree(tree, [board]) == (tree, [])
    assert repair_tree(tree, []) == (tree, [])
