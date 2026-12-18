"""Descriptive, explicitly bounded research report and exportable figures."""

import csv
import json


def report(root, folder, plan):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    decisions = json.loads((root / "04_evaluation/state_metrics.json").read_text())
    games = json.loads((root / "04_evaluation/rollout_metrics.json").read_text())
    baselines = json.loads((root / "04_evaluation/reference_results.json").read_text())
    audit = json.loads((root / "00_benchmark/reference_audit.json").read_text())
    selections = {seed: json.loads((root / f"teacher_seed_{seed}/03_programs/selections.json").read_text())
                  for seed in plan["teacher_seeds"]}
    rows = []
    for d, g in zip(decisions, games):
        assert (d["seed"], d["policy"]) == (g["seed"], g["policy"])
        selected = selections[d["seed"]].get(d["policy"], {})
        rows.append({"seed": d["seed"], "policy": d["policy"], "nodes": selected.get("nodes", "neural"),
                     "validation_agreement": selected.get("validation_agreement", "reference"),
                     "test_agreement": d["teacher_agreement"], "optimal_action_rate": d["optimal_action_rate"],
                     "immediate_deadlocks": d["immediate_deadlocks"], "solved": g["solved"], "cases": g["cases"],
                     "deadlocked_rollouts": g["deadlock"], "looped_rollouts": g["loop"], "timeout_rollouts": g["timeout"],
                     "illegal_rollouts": g["illegal"], "mean_excess_steps_on_solved": g["mean_excess_steps_on_solved"]})
    with (folder / "comparison.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.6), sharey=True, layout="constrained")
    names = {"board_tree": "Board tree", "move_tree": "Move tree", "squared_ensemble": "Squared ensemble", "ranking_ensemble": "Ranking ensemble"}
    colors = ("#6b7e99", "#17a989", "#d68d29", "#9358b8")
    for ax, seed in zip(axes, plan["teacher_seeds"]):
        for (method, name), color in zip(names.items(), colors):
            row = next(r for r in rows if r["seed"] == seed and r["policy"] == method)
            ax.scatter(row["nodes"], 100 * row["test_agreement"], label=name, color=color, s=65)
        ax.set(title=f"Teacher {seed}", xlabel="Total tree nodes (log scale)", xscale="log", ylim=(0, 100))
        ax.grid(alpha=.2)
    axes[0].set_ylabel("Held-out teacher agreement (%)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=4, frameon=False)
    fig.savefig(folder / "agreement_vs_size.png", dpi=170)
    fig.savefig(folder / "agreement_vs_size.svg")
    plt.close(fig)
    lines = ["# Sokoban: locked two-box transfer pilot", "",
             "## Experiment", "",
             f"60 generated 6×6 layouts, two boxes and two goals, {len(decisions) // 5} neural seeds. "
             "40 training layouts, 10 validation layouts, 10 held-out test layouts. Full D4 layout groups are disjoint. "
             "Layouts include walls and goals; box/player configurations share their layout's split.", "",
             f"Exact reverse BFS audited {audit['valid_configurations']:,} valid configurations, "
             f"including {audit['solvable_configurations']:,} solvable configurations; "
             f"Bellman-equation violations: {audit['bellman_errors']}. "
             "The solver minimizes walking actions, counting a push as one action, rather than minimizing pushes.", "",
             "Neural teachers are solver-supervised shared action scorers over 24 hand-designed features with two 64-unit ReLU layers. "
             "This is imitation learning with exact reference labels, not reward-only reinforcement learning. "
             "The loss maximizes probability of any shortest-path action. "
             f"Each teacher trains for {plan['epochs']} epochs on CPU; checkpoint selection uses validation optimal-action rate. "
             "Inference uses the learned score with legal-action masking only, without exact search, deadlock pruning, "
             "a goal override, or a history-dependent cycle escape.", "",
             "Features use geometry, normalized distances, static dead squares and reachable push positions. "
             "Static geometry preprocessing ignores other boxes and does not consult exact state-solution distances. "
             "Teacher and move programs share these features; board trees use four raw binary cell channels. "
             "Feature engineering and its computational cost are part of the method, outside tree-node counts.", "",
             "## Held-out results", "",
             "| Seed | Policy | Nodes | Teacher agreement | Optimal actions | Puzzles solved | Immediate deadlocks |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['seed']} | {r['policy']} | {r['nodes']} | {r['test_agreement']:.2%} | "
                     f"{r['optimal_action_rate']:.2%} | {r['solved']}/{r['cases']} | {r['immediate_deadlocks']} |")
    lines += ["", "![Agreement versus size](agreement_vs_size.png)", "", "## References and rollout rules", ""]
    for baseline in baselines:
        lines.append(f"- {baseline['policy']}: {baseline['solved']}/{baseline['cases']} puzzles solved; "
                     f"{baseline['deadlock']} deadlocks, {baseline['loop']} loops, {baseline['timeout']} timeouts.")
    lines += ["", f"Each policy starts from the same {plan['cases_per_level']} presampled solvable cases per test layout, "
              f"with both boxes initially off-goal and shortest solutions of at least four steps. Horizon: {plan['horizon']} actions. "
              "Exact unsolvability after a move is recorded as deadlock. A repeated state ends deterministic policies as a loop "
              "because their future would repeat. Random play may revisit states and continue to the horizon. "
              "Per-layout counts and excess steps on solved cases are retained in the rollout metrics. "
              "These cases are correlated within ten layouts, not 120 independent level designs.", "",
              "## Selection and checks", "",
              "All level groups and rollout starts are frozen before training. All three neural checkpoints and all program "
              "candidates are selected before test scoring. Program selection maximizes validation agreement to its teacher, "
              "then minimizes nodes and candidate name; no refitting. The two ensembles use the same features, board-equal "
              "action weights, depth/count grids and learning rate; only the residual objective differs. "
              "Classifier and regressor exports are checked numerically against sklearn on their training samples. "
              "Checkpoint reload inference is checked exactly. The solver receives an independent forward-BFS test on tiny levels "
              "plus the exhaustive Bellman audit on generated levels. Test-state diagnostics cover every solvable nonterminal "
              "configuration of the ten test layouts, not all possible Sokoban levels.", "",
              "## Limitations", "",
              "A greedy policy can loop even with high optimal-action accuracy. Teacher fidelity is not solution quality, "
              "and legal moves can create irreversible deadlocks. The small-layout, two-box distribution limits transfer; "
              "goals and walls vary, but board size and box count do not. Oracle training labels and feature engineering "
              "make this a domain-informed supervised pilot. Three seeds share a single level split. No significance claim, "
              "human interpretability result, full Sokoban verification, large-level capability or RL success is established.", "",
              "## Artifacts", "",
              "- [Comparison table](comparison.csv)",
              "- [All test-state metrics](../04_evaluation/state_metrics.json)",
              "- [Rollout results and per-layout counts](../04_evaluation/rollout_metrics.json)",
              "- [Counterexamples](../04_evaluation/counterexamples.json)",
              "- [Game traces](../04_evaluation/game_traces.json)",
              "- [Finite-domain reference audit](../00_benchmark/reference_audit.json)", ""]
    for seed in plan["teacher_seeds"]:
        lines += [f"### Teacher {seed}", "", f"- [Training summary](../teacher_seed_{seed}/01_teacher/training_summary.json)"]
        for method in names:
            lines.append(f"- [{method} policy](../teacher_seed_{seed}/03_programs/{method}/selected_program.txt)")
        lines.append("")
    (folder / "report.md").write_text("\n".join(lines))
    return rows
