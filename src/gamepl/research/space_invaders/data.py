"""Episode-disjoint scenario banks and labeled natural/counterfactual decisions."""

from dataclasses import asdict, replace
import json
import random

import numpy as np

from gamepl.games.space_invaders import Bullet, Config, State, initial, step
from gamepl.players.space_invaders_players import features, reference_action


def scenarios(count, seed, stress=False):
    rng, result = random.Random(seed), []
    for i in range(count):
        config = Config(rows=3 if stress else rng.choice((2, 3)), cols=6 if stress else rng.choice((4, 5, 6)),
            fleet_speed=rng.uniform(1.8, 2.3) if stress else rng.uniform(.8, 1.6),
            fire_interval=rng.randint(24, 36) if stress else rng.randint(45, 90),
            enemy_shot_speed=rng.uniform(7, 8.5) if stress else rng.uniform(4, 6))
        result.append({"id": i, "seed": rng.randrange(2**31), "config": asdict(config)})
    return result


def state_record(s, cfg, split, family, episode):
    return {"split": split, "family": family, "episode": episode, "state": asdict(s), "config": asdict(cfg)}


def restore(record):
    data = dict(record["state"])
    data["shots"] = tuple(Bullet(**b) for b in data["shots"])
    data["enemy_shots"] = tuple(Bullet(**b) for b in data["enemy_shots"])
    return State(**data), Config(**record["config"])


def prepare(folder, plan):
    banks, seen = {}, set()
    for split, count, seed in zip(("train", "validation", "test"), plan["scenario_counts"], plan["scenario_seeds"]):
        banks[split] = scenarios(count, seed)
        for record in banks[split]:
            if record["seed"] in seen:
                raise ValueError("Scenario seed crosses episode splits.")
            seen.add(record["seed"])
    for split, seed in zip(("validation", "test"), plan["stress_seeds"]):
        banks[split + "_stress"] = scenarios(plan["stress_episodes"], seed, stress=True)
        for record in banks[split + "_stress"]:
            if record["seed"] in seen:
                raise ValueError("Stress scenario seed overlaps another bank.")
            seen.add(record["seed"])
    (folder / "scenarios.json").write_text(json.dumps(banks, indent=2) + "\n")
    x, labels, split_labels, families, records, expert_results = [], [], [], [], [], []
    for split in ("train", "validation", "test"):
        for episode, spec in enumerate(banks[split]):
            cfg = Config(**spec["config"])
            s, rng = initial(spec["seed"], cfg), random.Random(plan["probe_seed"] + spec["seed"])
            while s.outcome == "live":
                if s.tick % plan["sample_stride"] == 0:
                    for family in ("natural", "threat_probe"):
                        if family == "threat_probe":
                            if rng.random() > plan["probe_fraction"]:
                                continue
                            b = Bullet(min(470., max(10., s.player + rng.uniform(-90, 90))), rng.uniform(430, 565),
                                       rng.uniform(-1.3, 1.3), rng.uniform(4, 8.5))
                            observation = replace(s, enemy_shots=s.enemy_shots + (b,))
                        else:
                            observation = s
                        x.append(features(observation, cfg))
                        labels.append(reference_action(observation, cfg))
                        split_labels.append(split)
                        families.append(family)
                        records.append(state_record(observation, cfg, split, family, episode))
                s = step(s, reference_action(s, cfg), cfg)
            expert_results.append({"split": split, "episode": episode, "outcome": s.outcome, "ticks": s.tick, "lives": s.lives})
            if (episode + 1) % 20 == 0:
                print(f"Shooter benchmark: prepared {episode + 1}/{len(banks[split])} {split} episodes.", flush=True)
    np.savez_compressed(folder / "decisions.npz", x=np.asarray(x), labels=np.asarray(labels),
                         split=np.asarray(split_labels), family=np.asarray(families))
    (folder / "decision_states.jsonl").write_text("".join(json.dumps(row) + "\n" for row in records))
    # Benchmark construction does not inspect neural or extracted test performance.
    (folder / "reference_collection.json").write_text(json.dumps(expert_results, indent=2) + "\n")
    (folder / "data_summary.json").write_text(json.dumps({"decisions": len(x),
        "counts": {s: {f: sum(a == s and b == f for a, b in zip(split_labels, families))
                        for f in ("natural", "threat_probe")} for s in ("train", "validation", "test")},
        "split_rule": "episode-disjoint seed banks; threat probes inherit their parent episode split",
        "threat_probes": "synthetic legal-coordinate bullet additions; not claimed to be observed rollouts",
        "reference": "holds fire while aiming/dodging; no learned strategic fire timing"}, indent=2) + "\n")
