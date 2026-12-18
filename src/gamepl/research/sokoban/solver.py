"""Exact shortest-walk distances by reverse BFS over a finite level graph."""

from collections import deque
from itertools import combinations

from gamepl.games.sokoban import State, solved, step


def states(level):
    for boxes in combinations(level.floor, len(level.goals)):
        for player in level.floor:
            if player not in boxes:
                yield State(player, boxes)


def predecessors(level, state):
    """Inverse walking and pushing transitions, verified against the forward rule."""
    for action in range(4):
        behind = level.neighbor(state.player, (action + 2) % 4)
        if behind not in level.floor or behind in state.boxes:
            continue
        previous = State(behind, state.boxes)
        yield previous
        ahead = level.neighbor(state.player, action)
        if ahead in state.boxes:
            boxes = tuple(b for b in state.boxes if b != ahead) + (state.player,)
            yield State(behind, boxes)


def distances(level):
    roots = [State(p, level.goals) for p in level.floor if p not in level.goals]
    result = dict.fromkeys(roots, 0)
    queue = deque(roots)
    while queue:
        state = queue.popleft()
        for previous in predecessors(level, state):
            if previous not in result:
                result[previous] = result[state] + 1
                queue.append(previous)
    return result


def optimal_moves(level, state, table):
    if state not in table or solved(level, state):
        return ()
    return tuple(a for a in range(4)
                 if (following := step(level, state, a)) is not None
                 and table.get(following, -1) == table[state] - 1)


def solution(level, state, table=None):
    table = distances(level) if table is None else table
    if state not in table:
        return None
    result = []
    while not solved(level, state):
        action = optimal_moves(level, state, table)[0]
        result.append(action)
        state = step(level, state, action)
    return result
