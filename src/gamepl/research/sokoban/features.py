"""Solver-free action features; static wall distances ignore all boxes."""

from collections import deque
from functools import lru_cache
from itertools import permutations

import numpy as np

from gamepl.games.sokoban import solved, step

FEATURE_NAMES = (
    "pushes a box", "solves level", "boxes on goals after", "new boxes on goals",
    "matching wall distance after", "matching distance change", "matching Manhattan after",
    "nearest player to box after", "reachable push positions after", "nearest push position after",
    "boxes on static dead squares after", "dead square count change", "legal moves after",
    "player on goal after", "box neighbors after", "box wall neighbors after",
    "reachable floor fraction after", "matching wall distance before", "boxes on goals before",
    "nearest push position before", "action up", "action right", "action down", "action left",
)


def flood(level, start, blocked=()):
    result, queue = {start: 0}, deque([start])
    while queue:
        p = queue.popleft()
        for a in range(4):
            q = level.neighbor(p, a)
            if q in level.floor and q not in blocked and q not in result:
                result[q] = result[p] + 1
                queue.append(q)
    return result


@lru_cache(maxsize=256)
def geometry(level):
    paths = {p: flood(level, p) for p in level.floor}
    # A static box can reach a goal only if reverse pushes have room for the player.
    safe, queue = set(level.goals), deque(level.goals)
    while queue:
        p = queue.popleft()
        for a in range(4):
            q = level.neighbor(p, a)
            behind = level.neighbor(q, a) if q >= 0 else -1
            if q in level.floor and behind in level.floor and q not in safe:
                safe.add(q)
                queue.append(q)
    return paths, safe


def summary(level, state):
    paths, safe = geometry(level)
    reach = flood(level, state.player, state.boxes)
    assignment = min(sum(paths[b].get(g, 36) for b, g in zip(state.boxes, order))
                     for order in permutations(level.goals))
    manhattan = min(sum(abs(b // level.width - g // level.width) + abs(b % level.width - g % level.width)
                        for b, g in zip(state.boxes, order)) for order in permutations(level.goals))
    pushes = []
    walls = adjacent = 0
    for b in state.boxes:
        for a in range(4):
            q = level.neighbor(b, a)
            behind = level.neighbor(b, (a + 2) % 4)
            walls += q not in level.floor
            adjacent += q in state.boxes
            if behind in reach and q in level.floor and q not in state.boxes:
                pushes.append(reach[behind])
    return (sum(b in level.goals for b in state.boxes), assignment, manhattan,
            min(paths[state.player].get(b, 36) for b in state.boxes), len(pushes), min(pushes, default=36),
            sum(b not in safe for b in state.boxes), sum(step(level, state, a) is not None for a in range(4)),
            int(state.player in level.goals), adjacent, walls, len(reach) / len(level.floor))


@lru_cache(maxsize=50000)
def move_features(level, state):
    before = summary(level, state)
    result = np.zeros((4, len(FEATURE_NAMES)), dtype=np.float32)
    legal = np.zeros(4, dtype=bool)
    for action in range(4):
        following = step(level, state, action)
        if following is None:
            continue
        legal[action] = True
        after = summary(level, following)
        result[action] = (
            state.boxes != following.boxes, solved(level, following), after[0] / 2,
            (after[0] - before[0]) / 2, after[1] / 36, (after[1] - before[1]) / 36,
            after[2] / 36, after[3] / 36, after[4] / 8, after[5] / 36,
            after[6] / 2, (after[6] - before[6]) / 2, after[7] / 4,
            after[8], after[9] / 8, after[10] / 8, after[11], before[1] / 36,
            before[0] / 2, before[5] / 36, *(int(action == a) for a in range(4)),
        )
    return result, legal


def board_features(level, state):
    if level.width != 6 or level.height != 6:
        raise ValueError("The board-cell research baseline requires a 6x6 level.")
    return np.asarray([[int(p not in level.floor), int(p in level.goals),
                        int(p in state.boxes), int(p == state.player)] for p in range(36)], dtype=np.float32).ravel()
