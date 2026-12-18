"""Separate trajectory fidelity, normal wave completion and stress limitations."""

import csv
import json


def build(root, folder, plan):
    summary = json.loads((root / "04_test/summary.json").read_text())
    rows = []
    for r in summary:
        selected = {}
        if r["seed"] != "reference" and r["policy"] != "neural_teacher":
            selected = json.loads((root / f"teacher_seed_{r['seed']}/02_programs/selections.json").read_text())[r["policy"]]
        row = {"seed": r["seed"], "policy": r["policy"], "nodes": selected.get("nodes"),
               "natural_teacher_agreement": r.get("natural_teacher_agreement"),
               "probe_teacher_agreement": r.get("threat_probe_teacher_agreement"),
               "natural_reference_agreement": r.get("natural_reference_agreement"),
               "probe_reference_agreement": r.get("threat_probe_reference_agreement")}
        for regime in ("normal", "stress"):
            for k in ("episodes", "cleared", "clear_rate", "mean_score", "mean_ticks", "mean_hits_taken"):
                row[f"{regime}_{k}"] = r[regime][k]
        rows.append(row)
    with (folder / "comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    methods = ("neural_teacher", "kinematic_tree", "trajectory_tree", "squared_ensemble", "ranking_ensemble")
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), layout="constrained")
    for i, method in enumerate(methods):
        records = [r for r in rows if r["policy"] == method]
        for ax, regime in zip(axes, ("normal", "stress")):
            values = [100 * r[regime + "_clear_rate"] for r in records]
            ax.bar(i, sum(values) / len(values), alpha=.65)
            ax.scatter([i - .12, i, i + .12], values, c="black", s=20, zorder=3)
    for ax, title in zip(axes, ("Normal held-out waves", "Faster-fire stress waves")):
        ax.set(title=title, ylabel="Waves cleared (%)", ylim=(0, 105))
        ax.set_xticks(range(len(methods)), [m.replace("_", " ") for m in methods], rotation=20, ha="right")
        ax.grid(axis="y", alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle("Space Invaders: means and three training seeds (not confidence intervals)", fontsize=12)
    fig.savefig(folder / "wave_completion.png", dpi=170)
    fig.savefig(folder / "wave_completion.svg")
    plt.close(fig)
    data_summary = json.loads((root / "00_benchmark/data_summary.json").read_text())
    lines = ["# Space Invaders: bounded arcade control pilot", "", "## Implementation and task", "",
        "Original single-wave Space Invaders-style engine and pixel/vector art, not a prebuilt game or pretrained player. "
        "The 480×640 arena has 2–3 rows and 4–6 columns of moving enemies, edge turns and descents, accelerating fleet "
        "movement as enemies die, player/enemy projectiles, shooting cooldown, three lives, hit immunity, scoring, "
        "wave completion, invasion, loss and timeout. Bunkers, UFO bonuses and the full original commercial game's rules "
        "are outside this bounded variant. The graphical client advances through increasingly hard waves; the research "
        "benchmark measures individual waves.", "",
        "Thirty fixed ticks/second. Player movement is clamped before projectile integration. Bullets and moving targets "
        "use relative swept axis-aligned rectangles with earliest contact along each bullet segment. Player bullets "
        "are processed oldest first; then enemy bullets. Enemy firing is seeded by scenario seed and tick. "
        "A firing alien can be killed in the same tick, and its already-spawned bullet remains valid. "
        "Immunity prevents multiple simultaneous bullets from taking multiple lives. Losing the final life has "
        "priority over a same-tick final kill, then clear/invasion/timeout checks follow. These are declared arcade "
        "semantics, not a physically exact rigid-body simulation.", "",
        "## Learning and state representation", "",
        "The reference predicts future front-row target x with reflected fleet motion, follows that aim with a ±4-pixel "
        "dead zone, and uses 14-tick projectile-clearance estimates to avoid imminent shots. It holds fire. "
        "Eighteen vector features include eight kinematic summaries plus target error, left/stay/right clearances, "
        "nearest threat time/error, cooldown, immunity, lives and enemy-shot speed. They are hand-designed trajectory "
        "abstractions, not learned visual perception. Fleet forecasts hold current speed/alive boundaries constant; "
        "future kills and vertical drop changes can make them approximate. Config parameters are provided noiselessly.", "",
        f"Three seeds {plan['teacher_seeds']}, 18→64 ReLU→64 ReLU→6 logits, trained for {plan['epochs']} CPU epochs "
        f"with Adam {plan['learning_rate']}, batch {plan['batch_size']}, cross-entropy and gradient clipping at five. "
        "Checkpoint selection maximizes aggregate validation reference agreement, earliest epoch breaks ties. "
        "This is reference-supervised imitation, not reinforcement learning. All six joint movement/fire actions "
        "are available at inference, with no reference-action override, action masking, tactical fallback or search. "
        "The reference labels use only the three fire-held actions, so the experiment does not demonstrate strategic "
        "fire timing, resource management or learning when to withhold fire.", "",
        f"The decision dataset has {data_summary['decisions']:,} states from reference trajectories sampled every "
        f"{plan['sample_stride']} ticks, plus synthetic near-player projectile additions. These threat probes use valid "
        "coordinates but are not claimed to be naturally observed game trajectories. Probe and natural fidelity "
        "are reported separately. All probes inherit the parent episode's split. Scenario seeds are disjoint across "
        "train/validation/test and stress banks. Actual closed-loop games start from the original initial states, "
        "not from injected probes. Future enemy shots depend on scenario seed, which is not a learned input.", "",
        "## Extraction", "",
        "Kinematic control trees use only the first eight summaries. Trajectory trees and squared/softmax-ranking "
        "residual ensembles use all 18 features. Training labels come from selected neural teachers; no test states "
        "are used for fitting/selection. Ensembles share samples, features, capacities and rate, with different residuals. "
        "Selection maximizes aggregate validation teacher agreement, then minimizes nodes/name; no refitting. "
        "Portable JSON/text include every threshold, six-vector leaf, aggregation and fixed action-index tie break. "
        "Exported fitted actions match sklearn. Node counts exclude trajectory code, simulation, summation and leaf-vector "
        "dimensionality; no human interpretability study is claimed.", "",
        "## Held-out results", "",
        "| Seed | Player | Nodes | Natural teacher fidelity | Threat-probe fidelity | Normal clears | Stress clears |",
        "|---|---|---:|---:|---:|---:|---:|"]
    fmt = lambda value: "—" if value is None else f"{value:.2%}"
    for r in rows:
        lines.append(f"| {r['seed']} | {r['policy']} | {r['nodes'] or '—'} | {fmt(r['natural_teacher_agreement'])} | "
                     f"{fmt(r['probe_teacher_agreement'])} | {r['normal_cleared']}/{r['normal_episodes']} | {r['stress_cleared']}/{r['stress_episodes']} |")
    lines += ["", "![Wave completion](wave_completion.png)", "", "## Fixed gates and interpretation", "",
        f"Reference and required neural/trajectory-program controllers must clear ≥{plan['minimum_clear_rate']:.0%} "
        "of normal waves. Neural natural/probe reference fidelity thresholds are "
        f"{plan['min_neural_fidelity']:.0%}/{plan['min_neural_probe_fidelity']:.0%}; program natural/probe teacher fidelity "
        f"thresholds are {plan['min_program_fidelity']:.0%}/{plan['min_program_probe_fidelity']:.0%}. "
        "No illegal actions are allowed. Raw-kinematic trees are controls, not required to meet trajectory-family gates. "
        "Validation must pass before test access. The same criteria apply to test, with no threshold relaxation. "
        "Normal clear rate is separate from state agreement. Failed games include destroyed, invaded and timed-out waves.", "",
        "Normal configs vary fleet speed .8–1.6, firing interval 45–90 ticks and enemy-shot speed 4–6; "
        "stress uses 3×6 enemies, fleet speed 1.8–2.3, interval 24–36 and shot speed 7–8.5. "
        "Stress is a descriptive evaluation outside those normal ranges, with no pass threshold or general robustness claim. "
        "Scenario seeds are paired across controllers; enemy fire uses the same counter-based random stream but its eligible "
        "shooter set depends on prior kills, so actual projectile trajectories need not be identical across policies. "
        "Mean ticks/hits/scores include failures and should not be read as clear-only speed or survival estimates.", "",
        "The reference, reactive tracker and random movement with held fire are controls. The reference itself is a "
        "handcrafted heuristic, not an optimal policy or exact game solution. Full continuous-state correctness is not "
        "verified; physics and safety are tested on finite cases. Three training seeds share one scenario split. "
        "Pixels, multi-wave generalization, learned firing strategy, human interpretability, statistical significance "
        "and universal strategic competence are not established. The test bank is now exposed; confirmatory tuning "
        "requires fresh scenarios.", "", "## Evidence", "",
        "- [Comparison CSV](comparison.csv)", "- [Validation gate](../03_validation/gate.json)",
        "- [Test gate](../04_test/gate.json)", "- [Every episode result and sampled traces](../04_test/episodes.json)",
        "- [Failure examples and full traces](../04_test/counterexamples.json)",
        "- [Dataset distribution](../00_benchmark/data_summary.json)", ""]
    for seed in plan["teacher_seeds"]:
        lines += [f"### Seed {seed}", "", f"- [Training](../teacher_seed_{seed}/01_teacher/summary.json)"]
        for method in ("kinematic_tree", "trajectory_tree", "squared_ensemble", "ranking_ensemble"):
            lines.append(f"- [{method}](../teacher_seed_{seed}/02_programs/{method}/selected_program.txt)")
        lines.append("")
    (folder / "report.md").write_text("\n".join(lines))
