"""Report imitation fidelity and closed-loop control separately."""

import csv
import json


def build(root, folder, plan):
    summary = json.loads((root / "04_test/summary.json").read_text())
    rows = []
    for r in summary:
        selected = {}
        if r["policy"] not in ("neural_teacher", "predictive_reference", "reactive_reference"):
            selected = json.loads((root / f"teacher_seed_{r['seed']}/02_programs/selections.json").read_text())[r["policy"]]
        row = {"seed": r["seed"], "policy": r["policy"], "nodes": selected.get("nodes"),
               "teacher_agreement": r.get("teacher_agreement"), "reference_agreement": r.get("reference_agreement"),
               "normal_returns": r["normal_returns"], "normal_cases": r["normal_cases"],
               "stress_returns": r["stress_returns"], "stress_cases": r["stress_cases"]}
        for opponent, games in r["matchups"].items():
            for key in ("win", "loss", "timeout", "own_points", "opponent_points"):
                row[f"{opponent}_{key}"] = games[key]
        rows.append(row)
    with (folder / "comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.5), sharey=True, layout="constrained")
    methods = ("kinematic_tree", "trajectory_tree", "squared_ensemble", "ranking_ensemble")
    for ax, seed in zip(axes, plan["teacher_seeds"]):
        for method in methods:
            r = next(r for r in rows if r["seed"] == seed and r["policy"] == method)
            ax.scatter(r["nodes"], 100 * r["teacher_agreement"], label=method.replace("_", " "), s=65)
        ax.set(title=f"Teacher {seed}", xlabel="Program nodes (log scale)", xscale="log", ylim=(0, 101))
        ax.grid(alpha=.2)
    axes[0].set_ylabel("Held-out teacher agreement (%)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncols=4, frameon=False)
    fig.savefig(folder / "agreement_vs_size.png", dpi=160)
    fig.savefig(folder / "agreement_vs_size.svg")
    plt.close(fig)
    lines = ["# Pong control and program-extraction pilot", "", "## Method and scope", "",
             "Original two-paddle Pong, unit-width 0.625-height arena, fixed 1/60-second control steps. "
             "Paddles move first and remain fixed during each ball integration interval. The engine integrates ball-wall, "
             "paddle-plane and score events at collision times. Paddles use a radius-expanded vertical hit interval; "
             "this is the declared arcade collision model, not exact rounded-corner rigid-body simulation. "
             "Impact offset determines return angle; speed rises 3.5% per paddle hit to a 1.25 cap. "
             "Serve randomness is explicitly seeded. Actions are up, stay, down; both sides use a mirrored left-paddle view.", "",
             "Three neural teachers imitate an analytic reference controller. This is supervised learning, not reward-only RL. "
             "Ten features include six normalized kinematic values plus reflected intercept, target-minus-paddle error, "
             "approaching flag and time to contact. Reflected intercept uses a triangular-wave wall reflection; target clamps "
             "that intercept to the paddle-center bounds, or recenters when the ball is moving away. These are hand-designed "
             "trajectory abstractions supplied to both teacher and trajectory programs. No reference-action override, "
             "runtime search or fallback is used by learned players. Raw-kinematic trees omit the four trajectory features.", "",
             f"Teachers have two 64-unit ReLU layers and three action logits, trained on CPU for {plan['epochs']} epochs "
             f"with Adam {plan['learning_rate']}, batch {plan['batch_size']}, cross-entropy and gradient clipping at norm 5. "
             "The checkpoint maximizes validation reference-action agreement; earliest epochs break ties. "
             "Training/validation/test decisions come from separate seeded synthetic, approximately class-balanced banks, "
             "not observed rollout frequency. Identical or vertically reflected states cannot cross bank boundaries. "
             "Their reference labels use a 0.009 target-error dead zone. World-state and scenario files are frozen before training.", "",
             "Extracted classifiers and vector-leaf ensembles imitate neural actions on training states only. "
             "Program selection maximizes validation teacher agreement, then minimizes total nodes and candidate name; "
             "no refitting. Squared and softmax-ranking residual ensembles share features, samples, depth/count grids and rate. "
             "All candidates and selections are retained. JSON and complete readable programs include normalization, "
             "aggregation and up/stay/down tie rules. Node counts exclude trajectory calculations and physics.", "",
             "## Fresh held-out results", "",
             "| Seed | Player | Nodes | Teacher agreement | Normal returns | Fast-shot returns | Random W/L/T | Reactive W/L/T | Predictive W/L/T |",
             "|---|---|---:|---:|---:|---:|---|---|---|"]
    for r in rows:
        fidelity = "—" if r["teacher_agreement"] is None else f"{r['teacher_agreement']:.2%}"
        matchup = lambda name: f"{r[name + '_win']}/{r[name + '_loss']}/{r[name + '_timeout']}"
        lines.append(f"| {r['seed']} | {r['policy']} | {r['nodes'] or '—'} | {fidelity} | "
                     f"{r['normal_returns']}/{r['normal_cases']} | {r['stress_returns']}/{r['stress_cases']} | "
                     f"{matchup('random')} | {matchup('reactive')} | {matchup('predictive')} |")
    lines += ["", "![Program agreement versus size](agreement_vs_size.png)", "", "## Readiness and interpretation", "",
              f"The validation gate precedes test access. For every neural controller and every selected trajectory tree/ensemble: "
              f"normal return rate ≥{plan['min_return_rate']:.0%}, fast-shot return rate ≥{plan['min_stress_return_rate']:.0%}, "
              f"and random-opponent match win rate ≥{plan['min_random_win_rate']:.0%}, with zero illegal actions. "
              f"Neural reference fidelity must be ≥{plan['min_neural_fidelity']:.0%}; program teacher fidelity must be "
              f"≥{plan['min_program_fidelity']:.0%}. The same gates apply to held-out test. Raw-kinematic trees are controls, "
              "not required to meet the trajectory-model gate. Failed gates stop progression and are not silently relaxed.", "",
              "Incoming shots are drawn randomly and retained only if the analytic reference successfully returns them in the "
              "actual physics engine, before learned models are trained. Return accuracy therefore concerns a reference-feasible "
              "conditional distribution, not arbitrary or physically impossible shots. Normal initial speeds are 0.6–1.2; fast-shot "
              "initial speeds are 1.25–1.5 (above training's 1.25 maximum). Paddle hits subsequently use the usual 1.25 speed cap. "
              "Fast-shot performance does not establish general out-of-distribution robustness. Initial-state records and every "
              "incoming outcome are retained; misses include examples for diagnosis.", "",
              f"Matches are first to {plan['points_to_win']}, capped at {plan['match_ticks']} steps "
              f"({plan['match_ticks'] / 60:g} simulated seconds), {plan['matches_per_opponent']} per opponent. "
              "Seats alternate, and match/serve/opponent randomness is paired across learned policies. "
              "A timed-out unfinished match is a timeout regardless of score; it is not counted as a win or a draw by score. "
              "Reactive and predictive opponents are comparisons, with no required win threshold. These opponents are handcrafted "
              "controllers, not optimal-game solutions. Predictive-vs-predictive rallies can last until timeout. "
              "The screen game plays to seven; the research match format is the first-to-three bounded format above.", "",
              "This is a three-seed single-benchmark, vector-state, feature-informed control pilot. "
              "It does not establish pixel-based perception, pure RL success, human interpretability, optimal competitive Pong "
              "or universal physics robustness. State agreement, return accuracy and match outcomes are different quantities. "
              "Program size does not include the cost of the hand-designed trajectory features. "
              "The test set is now exposed; confirmatory tuning needs fresh scenarios.", "",
              "## Evidence", "",
              "- [Comparison CSV](comparison.csv)", "- [Validation gate](../03_validation/gate.json)",
              "- [Test gate](../04_test/gate.json)", "- [Every test match and sampled traces](../04_test/matches.json)",
              "- [Every incoming-shot outcome](../04_test/incoming_results.json)",
              "- [Counterexamples](../04_test/counterexamples.json)",
              "- [Frozen benchmark notes](../00_benchmark/benchmark_notes.json)", ""]
    for seed in plan["teacher_seeds"]:
        lines += [f"### Seed {seed}", "", f"- [Training](../teacher_seed_{seed}/01_teacher/summary.json)"]
        for method in ("kinematic_tree", "trajectory_tree", "squared_ensemble", "ranking_ensemble"):
            lines.append(f"- [{method}](../teacher_seed_{seed}/02_programs/{method}/selected_program.txt)")
        lines.append("")
    (folder / "report.md").write_text("\n".join(lines))
