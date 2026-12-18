"""Readable cross-seed Connect Four research checkpoint."""

from gamepl.research.connect_four.extraction import METHODS
from gamepl.research.connect_four.files import (
    begin, file_hash, finish, load_plan, read_json, require, stage, write_json, write_table,
)


def report(arguments):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    root, plan = load_plan(arguments.run)
    sources, paths = {}, {}
    if plan.get("bounded_values"):
        sanity_folder = require(root / "00_learning_sanity")
        sources["learning_sanity"] = read_json(sanity_folder / "stage_complete.json")
    for seed in plan["teacher_seeds"]:
        paths[seed] = {name: require(stage(root, seed, name)) for name in ("train", "collect", "extract", "evaluate", "verify")}
        if plan.get("prepared_benchmark"):
            paths[seed]["quality"] = require(stage(root, seed, "quality"))
        for name, folder in paths[seed].items():
            sources[f"teacher_{seed}/{name}"] = read_json(folder / "stage_complete.json")
    folder = root / "06_research_report"
    if not begin(folder, {name: record["files"] for name, record in sources.items()}):
        return
    rows, paired, teacher_comparisons = [], [], []
    for seed, folders in paths.items():
        selected = read_json(folders["extract"] / "selected_methods.json")
        evaluation = read_json(folders["evaluate"] / "evaluation_details.json")
        checks = read_json(folders["verify"] / "tactical_check_details.json")
        if "quality" in folders:
            import csv
            with (folders["quality"] / "baseline_teacher_comparison.csv").open(newline="") as stream:
                teacher_comparisons += [{"Teacher seed": seed, **row} for row in csv.DictReader(stream)]
        for name in ("neural_teacher", *METHODS):
            game = evaluation[name]
            result = checks[name]["Teacher-example positions (sampled)"]
            rows.append({"Teacher seed": seed, "Player": METHODS.get(name, "Neural teacher"),
                         "Nodes": selected[name]["nodes"] if name in selected else "Reference",
                         "Validation agreement": f"{selected[name]['validation_agreement']:.2%}" if name in selected else "Reference",
                         "Test agreement": f"{game['test_agreement']:.2%}" if name in selected else "Reference",
                         "Random wins": game["random"]["wins"], "Random losses": game["random"]["losses"],
                         "Tactical losses": game["tactical"]["losses"], "Bounded-search losses": game["bounded_search"]["losses"],
                         "Randomized tactical losses": game.get("randomized_tactical", {}).get("losses", "Not evaluated"),
                         "Randomized search losses": game.get("randomized_search", {}).get("losses", "Not evaluated"),
                         "Missed wins on sampled boards": result["take_immediate_win"]["violations"],
                         "Avoidable immediate losses on sampled boards": result["avoid_immediate_loss"]["violations"]})
        squared = read_json(folders["extract"] / "squared_error_ensemble" / "extraction_details.json")
        ranking = read_json(folders["extract"] / "ranking_ensemble" / "extraction_details.json")
        lookup = {row["candidate"]: row for row in squared["candidates"]}
        for candidate in ranking["candidates"]:
            other = lookup[candidate["candidate"]]
            paired.append({"Teacher seed": seed, "Matched setting": candidate["candidate"],
                           "Ranking nodes": candidate["nodes"], "Squared-error nodes": other["nodes"],
                           "Ranking minus squared validation (percentage points)":
                           100 * (candidate["validation_agreement"] - other["validation_agreement"])})
    write_table(folder / "selected_player_comparison.csv", rows)
    write_table(folder / "matched_objective_comparison.csv", paired)
    if teacher_comparisons:
        write_table(folder / "baseline_teacher_comparison.csv", teacher_comparisons)
    write_json(folder / "source_records.json", sources)
    figure, axes = plt.subplots(1, len(paths), figsize=(5 * len(paths), 4.5), squeeze=False, layout="constrained")
    for axis, (seed, folders) in zip(axes[0], paths.items()):
        selected = read_json(folders["extract"] / "selected_methods.json")
        for index, (method, title) in enumerate(METHODS.items()):
            result = selected[method]
            axis.scatter(result["nodes"], 100 * result["validation_agreement"], color=f"C{index}", label=title)
        axis.set(xscale="log", xlabel="Tree nodes (log scale)", ylabel="Validation agreement (%)", title=f"Teacher {seed}")
        axis.grid(alpha=0.2)
    handles, labels = axes[0][0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncol=2, fontsize=8)
    figure.savefig(folder / "agreement_vs_size.png", dpi=180)
    figure.savefig(folder / "agreement_vs_size.svg")
    plt.close(figure)
    lines = ["# Connect Four research report", "",
             "Question: do the compact policy representations studied on Tic-tac-toe transfer to a larger game?", "",
             f"Teacher seeds: {plan['teacher_seeds']}; training episodes: {plan['episodes']:,}; device: {plan['device']}. "
             f"Collection games: {plan['collection_games']}; games per opponent: {plan['games']}; search depth: {plan['search_depth']} plies.", "",
             f"Learner: {plan.get('algorithm', 'DQN')}. Bounded action values: {plan.get('bounded_values', False)}.", "",
             f"Neural architecture: {plan.get('architecture', 'board_mlp')}. Tactical ranking loss weight: {plan.get('tactical_ranking_weight', 0)}.", "",
             f"Training opponents: {plan['opponents']}. Extraction uses the same independently sampled boards "
             "for each teacher. Mirror groups are disjoint across splits. Candidates are selected by validation agreement, then node count. "
             "The test split is used only in the evaluation stage after selection; any later tuning exposes it.", "",
             "| Seed | Player | Nodes | Validation | Test | Random wins/losses | Tactical losses | Search losses |",
             "|---|---|---:|---:|---:|---|---:|---:|"]
    for row in rows:
        lines.append(f"| {row['Teacher seed']} | {row['Player']} | {row['Nodes']} | {row['Validation agreement']} | "
                     f"{row['Test agreement']} | {row['Random wins']}/{row['Random losses']} | {row['Tactical losses']} | {row['Bounded-search losses']} |")
    lines += ["", "Full wins/draws/losses, seat-specific losses, and raw illegal forfeits are in each teacher's game_results.csv.", "",
              "![Agreement versus size](agreement_vs_size.png)", "", "## Matched objectives", "",
              "Squared-error and ranking use identical move features, unweighted action samples, capacity grids, and rate 0.5. "
              "Only residuals differ. Single move trees instead weight each board equally. Actual fitted structures can differ. "
              "See matched_objective_comparison.csv for every paired capacity setting.", "",
              "## Scope and interpretation", "",
              "- The search opponent is bounded and heuristic, not perfect. Repeated deterministic trajectories are not independent games.",
              "- Tactical checks are exact predicates on checked boards, but full state coverage is NOT exhaustive.",
              f"- The opening prefix covers all legal decision states through {plan['verification_plies']} plies. Other domains are sampled.",
              "- No exact eventual-minimax-outcome verification is claimed for Connect Four.",
              "- Move selection enforces legality. Program nodes exclude hand-designed feature calculations and aggregation.",
              "- State/mirror groups, not whole games, define splits; correlated trajectories may cross splits.",
              "- Sampled imitation fidelity differs from neural rollout frequency; teacher quality must be assessed separately.",
              "- Three seeds and one split are a transfer pilot, not statistical evidence of universal superiority.", "",
              "## Readable policies and counterexamples", ""]
    if plan.get("prepared_benchmark"):
        lines += ["## Teacher improvement experiment", "",
                  "A new benchmark was frozen before training, excluding every mirror group in the original benchmark. "
                  "Explicit tactical restart boards also exclude the new benchmark and constructed-case groups; ordinary "
                  "gameplay can still encounter related or identical states. Training remains reward based; tactical restarts "
                  "are hand-designed domain knowledge, not supervised action labels or a runtime tactical override.", "",
                  "Every teacher passed predeclared validation-only suitability criteria before extraction. "
                  "This screening is not a guarantee of strong play; randomized depth-limited opponents probe residual weaknesses. "
                  "Original teacher weights are re-evaluated on the same fresh validation benchmark in "
                  "baseline_teacher_comparison.csv. Training opponents and restart distributions both changed, so this "
                  "experiment does not isolate the contribution of either change.", "",
                  "Constructed tactical cases exercise horizontal/vertical wins and blocks, diagonal wins, and mirrored patterns. "
                  "They provide non-vacuous local coverage alongside the shallow prefix, not statistical generalization evidence.", ""]
        lines += ["### Randomized-opponent robustness", "",
                  "| Teacher seed | Player | Randomized tactical losses | Randomized search losses |",
                  "|---|---|---:|---:|"]
        for row in rows:
            lines.append(f"| {row['Teacher seed']} | {row['Player']} | {row['Randomized tactical losses']} | {row['Randomized search losses']} |")
        lines.append("")
    if plan.get("bounded_values"):
        lines += ["## Bounded Double DQN experiment", "",
                  "Online action values choose the legal bootstrap action; target-network values evaluate it. "
                  "A tanh output restricts values to [-1, 1], matching the terminal-reward return bounds. "
                  "Bounds do not by themselves establish calibration or correct move ranking. "
                  "The archived unbounded models retain their original inference semantics.", "",
                  "A [tiny training-only fit check](../00_learning_sanity/learning_sanity.md) passed before full training. "
                  "It exercises the same network/update helper but measures memorization on 24 training positions, "
                  "not generalization. The sanity weights are never used to initialize teachers. "
                  "Double targets and value bounds change together; no single-component causal claim is justified.", ""]
    if plan.get("architecture") == "shared_tactical":
        lines += ["## Shared tactical neural teacher", "",
                  "The teacher is a learned neural scorer shared across moves, with nine normalized tactical features "
                  "and two 64-unit hidden layers. It combines Double DQN reward loss with a weight-1, margin-0.1 "
                  "training loss that favors immediate wins and safe moves. This is additional rule-derived supervision. "
                  "At inference, only full-column masking is applied: there is no hard-coded win/block action override. "
                  "Teacher and extracted programs benefit from the same hand-designed features. "
                  "This is a domain-informed neural-teacher experiment, not evidence that raw-board reward-only RL "
                  "learned these tactical abstractions. Earlier raw-board failures remain the negative controls.", ""]
    for seed in paths:
        prefix = f"../teacher_seed_{seed}"
        lines += [f"### Teacher {seed}", "",
                  f"- [Dataset]({prefix}/02_teacher_examples/dataset_summary.md)",
                  f"- [Games]({prefix}/04_game_evaluation/game_results.csv)",
                  f"- [Tactical checks]({prefix}/05_tactical_checks/behavior_summary.md)",
                  f"- [Search game traces]({prefix}/05_tactical_checks/games_against_search.md)"]
        if plan.get("prepared_benchmark"):
            lines.append(f"- [Teacher suitability and paired baseline comparison]({prefix}/01b_teacher_quality/teacher_quality.md)")
        lines += [f"- [{title}]({prefix}/03_readable_policies/{method}/selected_program.txt)" for method, title in METHODS.items()]
        lines.append("")
    lines += ["Source hashes and settings are retained with every completed stage. These are newly generated results; "
              "the implementation has no built-in assumption that transfer succeeds.", ""]
    (folder / "report.md").write_text("\n".join(lines))
    finish(folder)
    print(f"Connect Four report: {folder / 'report.md'}", flush=True)
