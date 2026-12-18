"""Report reliable search separately from learned heuristic quality."""

import csv
import json


def build(root, folder, settings):
    summaries = json.loads((root / "04_test/summary.json").read_text())
    values = json.loads((root / "04_test/value_metrics.json").read_text())
    audit = json.loads((root / "00_benchmark/audit.json").read_text())
    rows = []
    for s in summaries:
        record = {k: s.get(k) for k in ("seed", "policy", "cases", "solved", "solve_rate", "median_expanded",
                                        "mean_expanded", "mean_scored", "mean_seconds", "mean_excess_steps",
                                        "neural_plan_first_action_agreement")}
        v = next((v for v in values if v["seed"] == s["seed"] and v["policy"] == s["policy"]), {})
        record["teacher_value_mae_steps"] = v.get("teacher_mae_steps")
        record["reference_value_mae_steps"] = v.get("reference_mae_steps")
        if s["policy"] not in ("uniform_cost", "neural_search", "new_neural_greedy", "original_neural_greedy"):
            selected = json.loads((root / f"teacher_seed_{s['seed']}/02_programs/selections.json").read_text())[s["policy"]]
            record["nodes"] = selected["nodes"]
        else:
            record["nodes"] = None
        rows.append(record)
    with (folder / "comparison.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ["# Sokoban planning follow-up", "", "## Result and readiness scope", "",
             "The readiness gates concern reliable bounded planning, not a search-free neural policy. "
             "All required planners must solve at least 95% of fixed validation cases before test evaluation, "
             "and at least 95% of fresh test cases. Original frozen results are preserved. "
             "Uniform-cost search and greedy policies are controls that separate search from learning.", "",
             "| Seed | Policy | Solved | Median expansions | Mean excess steps | Nodes | Teacher value MAE (steps) |",
             "|---|---|---:|---:|---:|---:|---:|"]
    def fmt(x):
        return "—" if x is None else f"{x:.2f}"
    for r in rows:
        lines.append(f"| {r['seed']} | {r['policy']} | {r['solved']}/{r['cases']} | {fmt(r['median_expanded'])} | "
                     f"{fmt(r['mean_excess_steps'])} | {r['nodes'] or '—'} | {fmt(r['teacher_value_mae_steps'])} |")
    lines += ["", "## Data and learning", "",
              f"{sum(settings['split_counts'])} fresh 6×6 two-box layouts: {settings['split_counts'][0]} train, "
              f"{settings['split_counts'][1]} validation, {settings['split_counts'][2]} test. "
              "All old layout symmetry groups are excluded, and full D4 groups remain disjoint between new splits. "
              "A layout includes floor geometry and goals; the same wall pattern may recur with different goals. "
              f"Each test layout supplies {settings['cases_per_level']} starts with both boxes off-goal and exact distance ≥4. "
              "These starts are correlated within layouts. The benchmark and protocol were fixed before training.", "",
              f"The reference audited {audit['valid_configurations']:,} configurations with {audit['bellman_errors']} "
              f"Bellman violations and no old-layout overlap. At most {settings['states_per_class']} solvable and "
              f"{settings['states_per_class']} unsolvable states per layout supply value training/validation examples. "
              "Solvable targets are shortest walking distances; unsolvable targets use the declared finite penalty 64. "
              "This penalty is a learning target, not an exact distance.", "",
              "Neural teachers receive the complete four-channel 6×6 board (144 inputs), with two 128-unit ReLU layers "
              "and a Softplus scalar head. They predict distance divided by 32. Training uses exact-solver supervision, "
              f"Huber loss, Adam {settings['learning_rate']}, batch {settings['batch_size']}, "
              f"{settings['epochs']} CPU epochs, seeds {settings['teacher_seeds']}. "
              "Checkpoint selection minimizes validation target MAE, with earliest-epoch ties. This remains supervised learning, not RL.", "",
              "## What changed at inference", "",
              "A learned value guides an explicit graph-search queue using g+h. Only legal U,R,D,L transitions are generated. "
              "Visited-state handling prevents infinite cycling; full paths are reconstructed and replay-validated. "
              "Search does not consult the reverse reference solver, training targets or solution tables. "
              "The heuristic is clipped to [0,64]. There is no oracle fallback or learned deadlock pruning. "
              f"The budget is {settings['search_budget']} unique expansions per start. Nodes are expanded once, so the learned "
              "search does not guarantee shortest paths; the zero-heuristic control does.", "",
              f"This benchmark's largest complete configuration graph has {audit['maximum_valid_states_per_layout']} states, "
              "fewer than the search budget. Consequently graph search can solve every solvable benchmark case even with "
              "a zero heuristic. **The solve-rate improvement is supplied by search and cycle handling, not proof that the "
              "neural representation fixed greedy planning.** Heuristic usefulness must be assessed through expansions, "
              "scoring cost, path overhead and the greedy controls. Search efficiency and shortest-path quality can disagree. "
              "No large-level competence or general search-budget guarantee is claimed.", "",
              "## Program extraction", "",
              "The extracted object is now a learned state-value heuristic inside a disclosed fixed planner, rather than "
              "the old one-step action classifier. Four representations are fitted only to neural values: raw-board tree, "
              "12-feature geometric tree, squared-error boosting, and absolute-error boosting. This is a distinct follow-up "
              "condition; the last ensemble is not the old ranking objective. The two boosting methods share features, "
              "training samples, capacities and rate, while their losses differ. Candidates minimize validation neural-value MAE, "
              "then nodes and name. There is no refitting or test-based selection. "
              "All tree constants, thresholds, scalar bias leaves and aggregation are exported to portable JSON; "
              "the text exports include the full search pseudocode. Runtime exports are checked against sklearn. "
              "Node counts include the boosting bias leaf but exclude feature code, queue, parent maps and closed set.", "",
              "Geometry features are the 12 state-summary features in sokoban_planner.py: boxes on goals, box-goal assignment "
              "wall/Manhattan distances, player-box distance, reachable push positions and nearest distance, static-dead-square "
              "box count, legal action count, player on goal, box adjacency, box-wall adjacency and reachable-floor fraction. "
              "Normalization divisors are [2,36,36,36,8,36,2,4,1,8,8,1]. Static geometry ignores other boxes; dynamic reachability "
              "respects them. The exact reference distance is never an inference feature.", "",
              "## Checks and evidence", "",
              "All teacher checkpoints and program selections are frozen before test scoring. Validation gates stop the run "
              "before opening test results if required planners fail. Every reported solution is replayed, checked for legality, "
              "repeated states, final solved status and length no shorter than the exact reference. Uniform-cost paths must "
              "equal exact shortest distances. Full case paths, failures, per-layout outcomes, inference timing and scoring "
              "counts are retained. Timing includes heuristic scoring and is descriptive for this CPU only.", "",
              "This is a three-seed, single-split, bounded planning pilot. It does not show statistically significant superiority, "
              "human interpretability, pure policy learning success or full Sokoban verification. The test split is now exposed; "
              "future method tuning needs another holdout for confirmatory claims.", "",
              "- [Validation gate](../03_validation/gate.json)",
              "- [Test gate](../04_test/gate.json)",
              "- [Full case plans and controls](../04_test/case_results.json)",
              "- [Per-layout outcomes and costs](../04_test/summary.json)",
              "- [Heuristic fidelity](../04_test/value_metrics.json)",
              "- [Reference audit](../00_benchmark/audit.json)", ""]
    for seed in settings["teacher_seeds"]:
        lines += [f"### Seed {seed}", "", f"- [Training](../teacher_seed_{seed}/01_teacher/summary.json)"]
        for method in ("board_value_tree", "geometry_value_tree", "squared_value_ensemble", "absolute_value_ensemble"):
            lines.append(f"- [{method}](../teacher_seed_{seed}/02_programs/{method}/selected_program.txt)")
        lines.append("")
    (folder / "report.md").write_text("\n".join(lines))
