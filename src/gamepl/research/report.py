"""Generate the readable research handoff from completed stage outputs."""

import csv

from gamepl.research.extraction import METHODS
from gamepl.research.output_files import (
    begin_stage, file_hash, finish_stage, load_plan, read_json, require_stage,
    software_versions, write_json, write_table,
)


def build_report(arguments):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    root, plan = load_plan(arguments.run)
    inputs, sources, runs = {}, {}, {}
    for seed in plan["teacher_seeds"]:
        stages = {name: require_stage(root, seed, name)
                  for name in ("train", "collect", "extract", "evaluate", "verify")}
        runs[seed] = stages
        for name, path in stages.items():
            digest = file_hash(path / "stage_complete.json")
            inputs[f"seed_{seed}_{name}"] = digest
            sources[str(path.relative_to(root))] = read_json(path / "stage_complete.json")
    folder = root / "06_research_report"
    if not begin_stage(folder, inputs):
        return
    rows, matched = [], []
    for seed, paths in runs.items():
        selections = read_json(paths["extract"] / "selected_methods.json")
        game_results = read_json(paths["evaluate"] / "evaluation_details.json")
        checks = read_json(paths["verify"] / "selected_policy_checks.json")
        for name in ("neural_teacher", *METHODS):
            game = game_results[name]
            selected = selections.get(name)
            rows.append({
                "Teacher seed": seed, "Player": METHODS.get(name, "Neural teacher"),
                "Total program nodes": selected["nodes"] if selected else "Not applicable",
                "Validation agreement": f"{selected['validation']['agreement']:.2%}" if selected else "Teacher reference",
                "Descriptive test agreement": f"{game['test_imitation']['agreement']:.2%}" if selected else "Teacher reference",
                "Random opponent: wins": game["against_random"]["wins"],
                "Random opponent: draws": game["against_random"]["draws"],
                "Random opponent: losses": game["against_random"]["losses"],
                "Perfect opponent: losses": game["against_perfect"]["losses"],
                "Exhaustive outcome errors": checks[name]["optimal_outcome"]["violations"],
            })
        squared = read_json(paths["extract"] / "squared_error_ensemble" / "extraction_details.json")
        ranking = read_json(paths["extract"] / "ranking_ensemble" / "extraction_details.json")
        lookup = {candidate["candidate"]: candidate for candidate in squared["candidates"]}
        for candidate in ranking["candidates"]:
            baseline = lookup[candidate["candidate"]]
            matched.append({
                "Teacher seed": seed, "Matched setting": candidate["candidate"],
                "Ranking nodes": candidate["nodes"], "Squared-error nodes": baseline["nodes"],
                "Ranking validation agreement": f"{candidate['validation']['agreement']:.2%}",
                "Squared-error validation agreement": f"{baseline['validation']['agreement']:.2%}",
                "Ranking minus squared (percentage points)": round(100 * (
                    candidate["validation"]["agreement"] - baseline["validation"]["agreement"]), 4),
            })
    write_table(folder / "selected_player_comparison.csv", rows)
    write_table(folder / "matched_objective_comparison.csv", matched)
    write_json(folder / "source_records.json", sources)
    write_json(folder / "software_versions.json", software_versions())
    figure, axes = plt.subplots(1, len(runs), figsize=(5 * len(runs), 4.8), squeeze=False, layout="constrained")
    for axis, (seed, paths) in zip(axes[0], runs.items()):
        selections = read_json(paths["extract"] / "selected_methods.json")
        for index, (method, title) in enumerate(METHODS.items()):
            result = selections[method]
            axis.scatter(result["nodes"], 100 * result["validation"]["agreement"],
                         color=f"C{index}", label=title, s=65)
        axis.set(xscale="log", xlabel="Total tree nodes (log scale)", ylabel="Validation agreement (%)",
                 title=f"Teacher seed {seed}")
        axis.grid(alpha=0.2)
    handles, labels = axes[0][0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", ncol=3, fontsize=8)
    figure.savefig(folder / "agreement_vs_program_size.png", dpi=180)
    figure.savefig(folder / "agreement_vs_program_size.svg")
    plt.close(figure)
    figure, axis = plt.subplots(figsize=(8, 4), layout="constrained")
    for seed, paths in runs.items():
        with (paths["train"] / "training_progress.csv").open(newline="") as stream:
            progress = list(csv.DictReader(stream))
        axis.plot([int(row["Episodes completed"]) for row in progress],
                  [float(row["Recent average training reward"]) for row in progress], label=f"Teacher {seed}")
    axis.set(xlabel="Training episodes", ylabel="Recent average training reward", title="Training progress (includes exploration)")
    axis.legend()
    axis.grid(alpha=0.2)
    figure.savefig(folder / "neural_training_progress.png", dpi=180)
    plt.close(figure)
    lines = ["# Tic-tac-toe research report", "", "## Research question", "",
             "Can an automatically extracted program imitate a neural game player while remaining small and retaining playing strength?", "",
             "## Experiment settings", "",
             f"Teacher seeds: {', '.join(map(str, plan['teacher_seeds']))}. Training episodes per teacher: {plan['training_episodes']:,}. "
             f"Device: {plan['device']}. Split seed: {plan['split_seed']}. Games per opponent: {plan['evaluation_games']:,}.", "",
             "Teachers learn from rewards against an equal mixture of random and fixed-minimax opponents. "
             "Datasets cover 4,520 reachable nonterminal boards and keep rotations/reflections together. "
             "Extraction fits training data and selects by validation agreement, breaking ties by total node count. "
             "Only selected policies receive descriptive test agreement and gameplay evaluation. "
             "Exhaustive diagnostics cover every extraction candidate.", "", "## Selected policies", "",
             "| Seed | Player | Nodes | Validation agreement | Test agreement* | Random W/D/L | Perfect-play losses | Outcome errors |",
             "|---|---|---:|---:|---:|---|---:|---:|"]
    for row in rows:
        lines.append(f"| {row['Teacher seed']} | {row['Player']} | {row['Total program nodes']} | "
                     f"{row['Validation agreement']} | {row['Descriptive test agreement']} | "
                     f"{row['Random opponent: wins']}/{row['Random opponent: draws']}/{row['Random opponent: losses']} | "
                     f"{row['Perfect opponent: losses']} | {row['Exhaustive outcome errors']} |")
    lines += ["", "*Test agreement is descriptive. The earlier exploratory pilot exposed this same board partition; "
              "it is not an untouched confirmatory test. The rebuilt implementation is a fresh experiment, "
              "not a promise to reproduce the old numbers bit for bit.", "",
              "![Agreement versus program size](agreement_vs_program_size.png)", "",
              "![Training progress](neural_training_progress.png)", "", "## Matched objective comparison", "",
              "The squared-error and ranking ensembles share after-move features, unweighted legal-action samples, "
              "depth limits 1/2/3, stage counts 1/5/10/20, learning rate 0.5, and selection rules. "
              "Only their training residuals differ. Actual tree structures and node counts may differ. "
              "The table compares each paired capacity setting, rather than attributing every selected-model difference to the objective.", "",
              "| Teacher seed | Setting | Ranking minus squared agreement (percentage points) |", "|---|---|---:|"]
    for row in matched:
        lines.append(f"| {row['Teacher seed']} | {row['Matched setting']} | {row['Ranking minus squared (percentage points)']:+.2f} |")
    lines += ["", "## How to interpret these results", "",
              "- Agreement measures imitation, not optimality. Several moves can have the same game value.",
              "- Program nodes exclude feature code, legal-move filtering, and aggregation. Small node counts alone do not establish human interpretability.",
              "- Fixed perfect play follows few trajectories. Zero losses against it do not establish perfect play against every legal opponent.",
              "- Outcome errors count boards where a move lowers the best achievable eventual win/draw/loss. They are not rollout loss rates.",
              "- Filtered legality is enforced, not learned. Unfiltered board-tree and neural behavior is recorded separately in behavior checks.",
              "- Immediate-win and immediate-safety preferences are stricter than eventual-outcome optimization in some states; minimax can violate them while remaining outcome-optimal.",
              "- This is exhaustive checking of a finite implemented game, not a symbolic proof or a human interpretability study.",
              "- A small number of teacher seeds and one previously exposed split support pilot observations, not broad statistical claims.", "",
              "## Read the policies and counterexamples", ""]
    for seed in runs:
        prefix = f"../teacher_seed_{seed}"
        lines += [f"### Teacher seed {seed}", "",
                  f"- [Dataset summary]({prefix}/02_teacher_examples/dataset_summary.md)",
                  f"- [Behavior checks and counterexamples]({prefix}/05_behavior_checks/behavior_summary.md)",
                  f"- [Games against perfect play]({prefix}/05_behavior_checks/games_against_perfect_play.md)", ""]
        lines += [f"- [{title}]({prefix}/03_readable_policies/{method}/selected_program.txt)" for method, title in METHODS.items()]
        lines.append("")
    lines += ["## Provenance", "", "Source artifact hashes and stage settings are in source_records.json. "
              "Exact package versions are in software_versions.json and run_settings.json. "
              "The repository documentation defines feature semantics and the ordered reproduction commands. "
              "Do not mix these regenerated outputs with historical pilot measurements.", ""]
    (folder / "report.md").write_text("\n".join(lines))
    finish_stage(folder)
    print(f"Research report: {folder / 'report.md'}", flush=True)
