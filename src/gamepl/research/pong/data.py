"""Frozen synthetic decision banks and physically reference-returnable serves."""

from dataclasses import asdict
import json
import math
import random

import numpy as np

from gamepl.games.pong import (BALL_RADIUS, HEIGHT, LEFT_PLANE, PADDLE_HALF, State,
                              intercept, reference_action, step, target)
from gamepl.players.pong_players import features


def decision_states(count, seed):
    rng, result = random.Random(seed), []
    while len(result) < count:
        speed, angle = rng.uniform(.55, 1.25), rng.uniform(-1.05, 1.05)
        direction = rng.choice((-1, 1))
        state = State(rng.uniform(LEFT_PLANE + .015, .91), rng.uniform(BALL_RADIUS, HEIGHT - BALL_RADIUS),
                      direction * speed * math.cos(angle), speed * math.sin(angle), right=rng.uniform(PADDLE_HALF, HEIGHT - PADDLE_HALF))
        desired = len(result) % 3 - 1
        if desired == 0:
            error = rng.uniform(-.009, .009)
        else:
            magnitude = rng.uniform(.0091, .04) if rng.random() < .6 else rng.uniform(.04, .35)
            error = magnitude * desired
        left = target(state) - error
        if PADDLE_HALF <= left <= HEIGHT - PADDLE_HALF:
            state = State(state.x, state.y, state.vx, state.vy, left, state.right)
            assert reference_action(state) == desired
            result.append(state)
    return result


def return_trial(initial, player, horizon=360):
    state = initial
    for tick in range(horizon):
        action = int(player(state))
        if action not in (-1, 0, 1):
            return {"outcome": "illegal", "ticks": tick}
        following = step(state, action, 0)
        if following.left_hits > state.left_hits:
            return {"outcome": "returned", "ticks": tick + 1}
        if following.point:
            return {"outcome": "missed", "ticks": tick + 1}
        state = following
    return {"outcome": "timeout", "ticks": horizon}


def incoming_states(count, seed, stress=False):
    rng, result = random.Random(seed), []
    attempts = 0
    while len(result) < count:
        attempts += 1
        if attempts > count * 100:
            raise ValueError("Cannot generate reference-feasible incoming shots.")
        speed = rng.uniform(1.25, 1.5) if stress else rng.uniform(.6, 1.2)
        angle = rng.uniform(-1.1, 1.1)
        state = State(rng.uniform(.25, .91), rng.uniform(BALL_RADIUS, HEIGHT - BALL_RADIUS),
                      -speed * math.cos(angle), speed * math.sin(angle),
                      rng.uniform(PADDLE_HALF, HEIGHT - PADDLE_HALF), rng.uniform(PADDLE_HALF, HEIGHT - PADDLE_HALF))
        if return_trial(state, reference_action)["outcome"] == "returned":
            result.append(state)
    return result


def canonical(state):
    values = (state.x, state.y, state.vx, state.vy, state.left, state.right)
    reflected = (state.x, HEIGHT - state.y, state.vx, -state.vy, HEIGHT - state.left, HEIGHT - state.right)
    return min(tuple(round(v, 12) for v in values), tuple(round(v, 12) for v in reflected))


def prepare(folder, plan):
    all_features, labels, split_names, records, seen = [], [], [], [], set()
    for split, count, seed in zip(("train", "validation", "test"), plan["decision_counts"], plan["decision_seeds"]):
        states = decision_states(count, seed)
        for state in states:
            key = canonical(state)
            if key in seen:
                raise ValueError("Decision bank has repeated or reflected cross-split states.")
            seen.add(key)
            all_features.append(features(state))
            labels.append(reference_action(state) + 1)
            split_names.append(split)
            records.append({"split": split, **asdict(state)})
    np.savez_compressed(folder / "decisions.npz", x=np.asarray(all_features), labels=np.asarray(labels), split=np.asarray(split_names))
    (folder / "decision_states.jsonl").write_text("".join(json.dumps(row) + "\n" for row in records))
    for split, seed in zip(("validation", "test"), plan["incoming_seeds"]):
        normal = incoming_states(plan["incoming_count"], seed)
        stress = incoming_states(plan["stress_count"], seed + 1, stress=True)
        (folder / f"{split}_incoming.json").write_text(json.dumps({"normal": [asdict(s) for s in normal],
             "stress": [asdict(s) for s in stress]}, indent=2) + "\n")
    (folder / "benchmark_notes.json").write_text(json.dumps({"decision_distribution": "synthetic, approximately class balanced; not rollout frequency",
        "trajectory_features": "analytic reflection/intercept supplied to teachers and trajectory programs",
        "incoming_filter": "only shots returned by the analytic reference, established before training",
        "normal_initial_speed": [.6, 1.2], "stress_initial_speed": [1.25, 1.5],
        "cross_split_identical_or_vertical_reflection_groups": 0}, indent=2) + "\n")
