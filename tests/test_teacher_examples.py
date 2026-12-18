from gamepl.research.dataset import reachable_boards, split_boards, symmetry_group
from gamepl.games.tic_tac_toe import legal_moves


def test_enumeration_covers_unique_nonterminal_boards():
    boards = reachable_boards()
    assert len(boards) == len(set(boards)) == 4520
    assert all(legal_moves(board) for board in boards)


def test_splits_are_complete_disjoint_and_symmetry_safe():
    splits = split_boards(42)
    assert [len(splits[name]) for name in ("training", "validation", "test")] == [3160, 683, 677]
    assert splits == split_boards(42)
    assert splits != split_boards(7)
    assert set().union(*(set(rows) for rows in splits.values())) == set(reachable_boards())
    groups = [{symmetry_group(board) for board in boards} for boards in splits.values()]
    for index, group in enumerate(groups):
        assert all(group.isdisjoint(other) for other in groups[index + 1:])


def test_rotations_and_reflections_share_group():
    board = (1, -1, 0, 0, 1, 0, -1, 0, 0)
    rotated = tuple(board[(2 - column) * 3 + row] for row in range(3) for column in range(3))
    reflected = tuple(board[row * 3 + 2 - column] for row in range(3) for column in range(3))
    assert symmetry_group(board) == symmetry_group(rotated) == symmetry_group(reflected)
