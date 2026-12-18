"""Immutable Sokoban rules. Cell indices are row-major; actions U,R,D,L."""

from dataclasses import dataclass

ACTIONS = ("up", "right", "down", "left")
DELTAS = ((-1, 0), (0, 1), (1, 0), (0, -1))


@dataclass(frozen=True, order=True)
class State:
    player: int
    boxes: tuple[int, ...]

    def __post_init__(self):
        object.__setattr__(self, "boxes", tuple(sorted(self.boxes)))


@dataclass(frozen=True)
class Level:
    width: int
    height: int
    floor: tuple[int, ...]
    goals: tuple[int, ...]
    name: str = "Warehouse"

    def __post_init__(self):
        object.__setattr__(self, "floor", tuple(sorted(self.floor)))
        object.__setattr__(self, "goals", tuple(sorted(self.goals)))
        if (self.width < 3 or self.height < 3 or len(set(self.floor)) != len(self.floor)
                or not self.goals or len(set(self.goals)) != len(self.goals)
                or not set(self.goals) <= set(self.floor)
                or any(p < 0 or p >= self.width * self.height for p in self.floor)):
            raise ValueError("Invalid level geometry or goals.")

    def neighbor(self, cell, action):
        dr, dc = DELTAS[action]
        row, col = divmod(cell, self.width)
        row, col = row + dr, col + dc
        return row * self.width + col if 0 <= row < self.height and 0 <= col < self.width else -1

    def validate(self, state):
        if (len(state.boxes) != len(self.goals) or len(set(state.boxes)) != len(state.boxes)
                or state.player in state.boxes or state.player not in self.floor
                or not set(state.boxes) <= set(self.floor)):
            raise ValueError("Invalid Sokoban state.")


def solved(level, state):
    return state.boxes == level.goals


def step(level, state, action):
    """Return following state or None for a blocked action; no box pulling."""
    if action not in range(4):
        raise ValueError("Action must be 0..3 (up, right, down, left).")
    following = level.neighbor(state.player, action)
    if following not in level.floor:
        return None
    boxes = set(state.boxes)
    if following in boxes:
        destination = level.neighbor(following, action)
        if destination not in level.floor or destination in boxes:
            return None
        boxes.remove(following)
        boxes.add(destination)
    return State(following, tuple(boxes))


def legal_moves(level, state):
    return tuple(a for a in range(4) if step(level, state, a) is not None)


def parse_level(text, name="Warehouse"):
    lines = text.strip("\n").splitlines()
    if not lines or len(set(map(len, lines))) != 1:
        raise ValueError("Level rows must have equal width.")
    floor, goals, boxes, players = [], [], [], []
    for row, line in enumerate(lines):
        for col, mark in enumerate(line):
            if mark not in "# .@$*+":
                raise ValueError(f"Unknown level character: {mark}")
            cell = row * len(line) + col
            if mark != "#":
                floor.append(cell)
            if mark in ".*+":
                goals.append(cell)
            if mark in "$*":
                boxes.append(cell)
            if mark in "@+":
                players.append(cell)
    if len(players) != 1:
        raise ValueError("A level needs exactly one player.")
    level = Level(len(lines[0]), len(lines), tuple(floor), tuple(goals), name)
    state = State(players[0], tuple(boxes))
    level.validate(state)
    return level, state


def render_ascii(level, state):
    chars = ["#"] * (level.width * level.height)
    for p in level.floor:
        chars[p] = "." if p in level.goals else " "
    for p in state.boxes:
        chars[p] = "*" if p in level.goals else "$"
    chars[state.player] = "+" if state.player in level.goals else "@"
    return "\n".join("".join(chars[r * level.width:(r + 1) * level.width]) for r in range(level.height))
